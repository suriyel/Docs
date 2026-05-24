---
title: Redis 封装与使用约束
tags: [architecture, third-party, redis]
status: stable
owners: ['@platform-arch']
updated: 2026-05-24
---

# Redis 封装与使用约束

> 一句话：Redis 用于覆盖计算任务状态机、热点数据缓存与分布式锁，是易失缓存层而非权威存储，所有访问经 `cache-service` 封装，必须显式 TTL、禁止当数据库用。

## 用途与选型

- 解决什么问题：(1) 计算任务实时状态（排队/运行/进度百分比/完成/失败）的高频读写；(2) 热点数据缓存——工程元信息、站点参数表、坐标系/天线方向图等读多写少的字典；(3) 分布式锁，保证同一工程的计算任务不被重复触发；(4) 前端轮询任务进度的快速读。
- 版本基线：Redis 7.2（生产部署 3 主 3 从 Cluster 模式），Java 侧 Lettuce 6.3 + Spring Data Redis，Python 侧 `redis-py` 5.x。
- 选型理由 / 重大决策：任务状态读写 QPS 高、对延迟敏感且可容忍重启丢失（权威状态仍在 PostGIS 与 Kafka 事件流），Redis 的内存读写与原子操作（`INCR`/`HSET`/Lua）最契合；无需为此引入独立 ADR。

## 封装边界

- 统一入口 / 包装层：`cache-service` 模块。封装统一 key 命名规则、强制 TTL、序列化（JSON/Protobuf）、Cluster 路由与连接池；分布式锁统一用封装的 `Redisson` RLock，禁止手写 `SETNX`。
- Key 命名强制前缀分域：`{tenant}:{project}:task:{taskId}`、`{tenant}:cache:station:{id}`，便于按租户/工程隔离与批量清理（见 [data-isolation.md](../constraints/data-isolation.md)）。
- 禁止直接调用原始 API 的场景：
  - 禁止业务代码直连 `Jedis`/裸连接自管 key——绕过 TTL 与命名规则会造成 key 泄漏与跨租户串读。
  - 禁止用 `KEYS *` 扫描——Cluster 下阻塞，必须用 `SCAN` 且带租户前缀。

## 使用约束

- 所有缓存 key 必须设 TTL：热点字典缓存默认 1 小时、任务状态默认 24 小时（任务终态后保留供查询），禁止写无过期 key。
- 缓存只作旁路（cache-aside）：读未命中回源 PostGIS 并回填，写操作先写权威库再删缓存（不更新缓存），避免脏读。
- 单 value ≤ 100KB；大对象（如完整覆盖结果）禁止入 Redis，只缓存其对象存储 URI 与摘要。
- 分布式锁必须设租约超时（默认 30s）+ 看门狗续租，业务完成显式释放；禁止无超时锁导致死锁。
- 计数/进度更新用原子操作（`HINCRBY`/Lua 脚本），禁止「读-改-写」非原子更新进度。
- 跨 key 的多写操作若在 Cluster 必须用 hash tag（`{project}`）确保同槽，否则禁止用 `MSET`/事务。

## 已知坑

- Cluster 模式下 Lua 脚本与 `MULTI` 事务要求所有 key 同槽，跨槽直接报 `CROSSSLOT`；任务状态相关 key 必须用 `{taskId}` hash tag 收敛到同槽。
- `EXPIRE` 与读操作竞态：缓存击穿（大量并发读同一过期热 key 同时回源）会瞬时压垮 PostGIS——热点字典用「逻辑过期 + 互斥重建」而非物理 TTL 失效。
- 把任务进度当唯一真相会在 Redis 重启/主从切换丢失时导致进度回退——权威进度以 Kafka `coverage.task.status` 事件为准，Redis 仅作加速读。
- Lettuce 在 Cluster 拓扑变更（故障转移）时若未开启 `topology refresh`，会持续连旧节点报错——必须开启自适应拓扑刷新。
- 大 key（误存大 value 或大 Hash）在 Cluster 迁移槽时会阻塞，必须监控 `bigkeys` 并拦截超限写入。
- `redis-py` 默认连接不开 `socket_keepalive`，长连接被中间网络设备静默断开后首次请求报错；封装层须开 keepalive + 重试。
