---
title: 覆盖预测任务调度与并行
tags: [engineering, scheduling]
status: stable
updated: 2026-05-24
---

# 覆盖预测任务调度与并行

规划项目一次提交可能包含上万个基站的覆盖预测，需异步排队、按优先级调度、失败重试，并把重活分发到 Spark 集群并行计算。本文记录基于 Kafka + Spark 的任务调度链路与踩坑。

## 背景 / 现象

链路：Spring 服务 `task-orchestrator` 接收预测请求 → 拆分为站级子任务 → 投递 Kafka → Spark Streaming/批作业消费并调 C++ 内核 → 结果写 PostGIS + Redis。早期问题：单 topic 单分区导致大项目「堵车」，小项目排在后面饿死；内核偶发崩溃导致整批作业失败无重试；重复消费导致同一站算两遍写脏数据。

## 做法 / 排查步骤

1. 任务拆分与分区设计。按「项目 + 站」拆子任务，Kafka topic `coverage-task` 设 24 分区，key 用 `projectId`（保证同项目有序、便于聚合），但避免单大项目占满分区 —— 对超大项目按 `projectId#bucket(siteId % 8)` 二次散列，打散到多分区并行。

2. 优先级调度。Kafka 本身无优先级，用**多 topic 分级**实现：`coverage-task-high`、`coverage-task-normal`、`coverage-task-low`。消费端按加权轮询拉取（high:normal:low = 5:3:1），用 `KafkaConsumer.pause()/resume()` 在 high 积压时暂停低优先级分区：
   ```java
   if (lag(highTopic) > THRESHOLD) consumer.pause(lowPartitions);
   else consumer.resume(lowPartitions);
   ```
   交互式「单站试算」走 high，夜间全量批跑走 low。

3. 幂等与去重。每个子任务带确定性 `taskId = sha256(projectId|siteId|paramHash)`，计算前用 Redis `SET taskId 1 NX EX 3600` 抢占；已存在则跳过。结果写 PostGIS 用 `INSERT ... ON CONFLICT (project_id, site_id, param_hash) DO UPDATE`，保证重复消费不产生脏数据。

4. 重试与死信。消费失败分两类：
   - 可重试（内核临时 OOM、DEM IO 超时）：本地退避重试 3 次（1s/4s/16s 指数退避）。
   - 不可重试（参数非法、DEM 缺失）：直接转投死信 topic `coverage-task-dlq`，带 `failReason` 头，人工/补偿任务消费。
   超过重试上限的也进 DLQ，绝不无限重试堵塞分区。提交 offset 必须在结果写库成功之后（手动 `commitSync`），实现 at-least-once。

5. Spark 端并行。大批量用 Spark 批作业而非逐条消费：从 Kafka 偏移区间读一批 → `repartition(200)` 按站均衡 → `mapPartitions` 内每分区加载一次 DEM tile 复用、调内核 `.so`：
   ```bash
   spark-submit --conf spark.executor.instances=20 --conf spark.executor.cores=4 \
     --conf spark.dynamicAllocation.enabled=true \
     --conf spark.dynamicAllocation.maxExecutors=40 \
     --conf spark.task.maxFailures=4 coverage-batch.jar --offset-range ...
   ```
   开 `dynamicAllocation` 让批高峰自动扩容，`spark.task.maxFailures=4` 容忍偶发节点抖动。

6. 监控与排查积压。看 Kafka lag：`kafka-consumer-groups.sh --bootstrap-server kafka:9092 --describe --group coverage-worker`，关注 high topic 的 `LAG`；Spark 看 stage 倾斜（个别 task 远慢 —— 多半是某站落在巨大 DEM 区域，需进一步分块）。Redis 看 `INFO keyspace` 确认去重键无异常膨胀。

## 注意事项
- 提交 offset 一定在「结果落库」之后，否则崩溃会丢任务（漏算）；配合幂等键即使重复消费也安全。
- 优先级用多 topic + pause/resume，不要试图在单 topic 里排序；同时 high topic 要单独留分区与消费线程，避免被 low 饿死的反向问题。
- DLQ 必须有人消费或告警，否则不可重试任务静默堆积。设 `coverage-task-dlq` 消息数告警阈值。
- Spark `repartition` 数要随站数与集群核数调，过大导致小任务调度开销，过小导致倾斜；经验值为 executor 总核数的 2~3 倍。
