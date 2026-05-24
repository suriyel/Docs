---
title: Spark 封装与使用约束
tags: [architecture, third-party, spark]
status: stable
owners: ['@platform-arch']
updated: 2026-05-24
related:
  - ../../decisions/0005-distributed-compute-framework.md
---

# Spark 封装与使用约束

> 一句话：Spark 是大范围覆盖预测的分布式计算调度框架，按网格分块并行调用 C++ 计算内核，所有作业经 `coverage-compute` 封装提交，禁止业务直接写散乱 RDD/收集大栅格回 Driver。

## 用途与选型

- 解决什么问题：把一个大范围（城市/省级）覆盖预测任务，按地理网格切块（tile）分发到集群并行计算，每个 task 在 executor 上调用 C++ 计算内核（JNI/进程）算单块路损与场强，最后按块拼接为整幅覆盖栅格写出对象存储。
- 版本基线：Apache Spark 3.5.1（Scala 2.12），运行于 Kubernetes（spark-on-k8s-operator），PySpark 提交；C++ 内核以 sidecar 进程 + 共享内存方式被 executor 调用。
- 选型理由 / 重大决策：覆盖计算天然「网格可并行、计算密集、数据量大」，需弹性资源与失败重算，Spark 的分区调度 + 推测执行 + K8s 弹性优于 Flink/自研调度——详见 [0005-distributed-compute-framework.md](../../decisions/0005-distributed-compute-framework.md)。

## 封装边界

- 统一入口 / 包装层：`coverage-compute`（PySpark 作业模板 + 提交 SDK）。封装分块策略、坐标系/分辨率参数注入、C++ 内核调用桥、结果 COG 写出与 Kafka 状态回报。
- 作业提交经 `task-messaging` 消费 `coverage.task.submit` 后由调度器拉起 SparkApplication CR，禁止人工 `spark-submit` 直连生产集群。
- 禁止直接调用原始 API 的场景：
  - 禁止 `collect()` / `toPandas()` 把整幅覆盖栅格拉回 Driver——必有 OOM。
  - 禁止在算子里隐式持有 GDAL/JNI 句柄跨 task 复用——非线程安全且不可序列化。

## 使用约束

- 分块粒度遵循 [compute-data-volume.md](../constraints/compute-data-volume.md)：单 task 计算网格不超过约定上限（默认 2048×2048 像元/块），过大块必须二次切分；分区数按总像元数估算，避免单分区过载。
- 坐标系与分辨率参数由 Driver 统一下发并随分块广播（broadcast），禁止 executor 内各自读配置导致跨块投影/分辨率不一致。
- C++ 内核调用必须无状态、按块幂等，task 可被推测执行重复跑而结果一致；内核崩溃由 Spark 重试，超过重试阈值标记该块失败而非整作业失败。
- 中间结果（分块栅格）写临时对象存储路径，作业成功后原子改名为最终路径；禁止直接写最终路径以免半成品污染。
- 进度按「已完成块数/总块数」经封装层节流回报 Kafka（≥5s 一次），禁止每块都发事件压垮 Kafka。
- Executor 内 `GDAL_CACHEMAX` 与堆外内存须与 K8s pod limit 对齐，禁止使用默认百分比缓存。

## 已知坑

- 网格分块若按经纬度（度）等分，高纬度地区每块实际地面面积与像元数差异大，会造成严重数据倾斜——必须在投影（UTM 米制）坐标系下按面积等分。
- C++ 内核经 JNI 调用时，executor 复用 JVM 导致 native 内存泄漏累积 OOMKilled——必须配置 executor 处理一定 task 数后回收，并监控 RSS 而非仅 JVM 堆。
- 推测执行对「写对象存储」的 task 危险：两个副本同时写同一最终路径会损坏 COG——结果写必须经临时路径 + 原子改名（见上）。
- 大量小分块导致 task 调度开销压过计算；分块数控制在每 executor 核数的 2~3 倍量级，避免「百万小 task」。
- `spark.sql.shuffle.partitions` 默认 200 对拼接阶段不合适，覆盖结果拼接基本无 shuffle，误用会徒增空 task；拼接走 partition 对齐避免 shuffle。
- K8s 动态分配下 executor 被抢占（spot 节点）时，未持久化的分块结果丢失需重算——临时结果必须落对象存储而非仅在 executor 本地盘。
