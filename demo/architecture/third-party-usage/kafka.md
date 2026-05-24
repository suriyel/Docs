---
title: Kafka 封装与使用约束
tags: [architecture, third-party, kafka]
status: stable
owners: ['@platform-arch']
updated: 2026-05-24
related:
  - ../../decisions/0005-distributed-compute-framework.md
---

# Kafka 封装与使用约束

> 一句话：Kafka 是覆盖预测任务的异步派发与状态事件总线，所有生产/消费必须经 `task-messaging` 封装层，消息体一律 Avro + Schema Registry，禁止业务方自管裸 `KafkaProducer`。

## 用途与选型

- 解决什么问题：解耦「任务提交（API/前端）」与「分布式计算执行（Spark 作业）」。承载三类流量：覆盖计算任务下发（`coverage.task.submit`）、任务进度/状态事件（`coverage.task.status`）、计算完成结果就绪通知（`coverage.result.ready`）。
- 版本基线：Apache Kafka 3.7（KRaft 模式，已弃用 ZooKeeper），客户端 `kafka-clients` 3.7.x；Schema Registry 用 Confluent 7.6 兼容版，序列化 Avro 1.11。
- 选型理由 / 重大决策：覆盖计算是长耗时（分钟到小时级）、可重试、需削峰的批任务，要求至少一次投递 + 分区有序 + 消费者组弹性扩缩，Kafka 优于 RabbitMQ 的吞吐与回溯能力——配套分布式计算框架选型见 [0005-distributed-compute-framework.md](../../decisions/0005-distributed-compute-framework.md)。

## 封装边界

- 统一入口 / 包装层：Java 侧 `task-messaging`（基于 Spring Kafka），暴露 `TaskEventPublisher` 与 `@TaskListener`；自动注入幂等 Producer、Schema Registry、链路追踪 traceId 与统一错误处理。
- Topic / Schema 由平台集中管理：Topic 创建走 IaC（Terraform），Avro schema 走 CI 校验兼容性后注册，禁止运行期建 Topic 或自动注册 schema。
- 禁止直接调用原始 API 的场景：
  - 禁止业务代码 `new KafkaProducer()` / `new KafkaConsumer()` 自管连接——绕过幂等、监控与 schema 校验。
  - 禁止用 String/JSON 直接 `send`——必须 Avro，保证跨语言（Java 生产、Python 消费）schema 一致。

## 使用约束

- Producer 必须开启幂等（`enable.idempotence=true`, `acks=all`），任务提交不得丢、不得重复触发重复计算。
- 任务消息必须以「工程 ID」作为 partition key，保证同一工程的任务事件分区有序；禁止用随机 key 导致同工程状态乱序。
- Consumer 必须手动提交位移（`enable.auto.commit=false`），且在结果落地（PostGIS/对象存储）成功后再提交，保证至少一次语义。
- 单条消息 ≤ 1MB；覆盖任务参数若含大范围几何/栅格引用，消息体只放对象存储 URI 与参数摘要，禁止把栅格塞进消息。
- 所有消费逻辑必须幂等（按 `taskId` 去重）；消费失败重试 3 次后转入死信 Topic `*.dlq`，禁止无限重试阻塞分区。
- Schema 演进只允许向后兼容变更（加带默认值字段），禁止删字段/改类型。

## 已知坑

- KRaft 模式下 controller quorum 与 broker 混部时，单节点磁盘满会同时拖垮元数据——生产必须 controller 独立部署且监控 `__cluster_metadata` 分区。
- 长耗时消费（覆盖计算单任务可能跑数十分钟）会触发消费者组 rebalance 把分区抢走导致重复消费——必须用「拉取任务即提交、计算异步化」或调大 `max.poll.interval.ms`，并配合 `taskId` 幂等兜底。
- 消费者 `max.poll.records` 默认 500，遇大消息批会超 `fetch.max.bytes` 卡死——大消息场景调小到 50 并显式设 `fetch.max.bytes`。
- Avro `union`/默认值缺失会导致跨版本反序列化失败，且 Python `fastavro` 与 Java Avro 对 logicalType（timestamp-millis）解释需对齐，否则时间戳错位。
- 死信 Topic 不设监控 = 任务静默丢失；DLQ 必须接告警，积压即触发人工介入。
- 同 consumer group 实例数超过分区数会有空闲消费者；分区数需按峰值并发预留（默认每 Topic 12 分区）。
