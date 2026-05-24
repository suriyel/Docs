---
title: 0005. 覆盖预测分布式计算框架选型
tags: [adr, spark, kubernetes, distributed-compute]
status: accepted
updated: 2026-05-24
---

# 0005. 覆盖预测分布式计算框架选型

## 状态
accepted（2026-04 起生效）

## 背景（Context）
单站覆盖预测靠 C++ 内核（见 0002）已能微秒级算单点，但全网级任务规模巨大：一个省级规划任务可达数万站、覆盖区相互重叠，需算 10^10~10^11 个栅格点，并在 Best Server 阶段做跨站聚合（每栅格取最强服务小区）。单机数小时不可接受，需横向扩展到几十~上百核，且任务负载波动大（日常少量重算 vs 全网重规划的洪峰），要求弹性伸缩、按需占用资源。

约束与驱动因素：

- **两类负载**：站级「Map」式独立计算（高度并行、CPU 密集，落在 C++ 内核）；以及栅格级「Reduce/聚合」（Best Server、重叠覆盖、干扰矩阵——需跨站按栅格 shuffle 聚合）。后者是分布式难点。
- **数据本地性**：DEM/地物瓦片大，需按地理分区调度，让计算靠近数据，减少瓦片重复拉取。
- **弹性与多租户**：与平台其他服务（API、PostGIS、Kafka、Redis）共用 K8s 集群，要能按队列优先级抢占、洪峰扩容、空闲回收。
- **容错**：长任务中途节点失败需局部重算而非整体重来。
- **团队栈**：上层用 Python/JVM，内核 C++ 经 pybind11 暴露（见 0002），框架需能高效调用本地 C++ 而非纯 JVM 闭环。

候选：Spark on Kubernetes、自研分布式调度、Dask。

## 决策（Decision）
**采用 Spark on Kubernetes（PySpark + K8s 动态资源分配）作为覆盖预测分布式计算框架。**

- 任务编排：将规划区按地理网格（瓦片分区）切片，作为 Spark 分区分发到 executor；每 executor 内调用 0002 的 C++ 内核（pybind11，零拷贝传 numpy）做站级批量计算。
- 聚合阶段：Best Server / 重叠覆盖用 Spark 的 `reduceByKey`/`combineByKey` 按栅格键聚合，利用其成熟 shuffle 实现跨站归并。
- 部署：Spark Driver/Executor 以 Pod 形式跑在 K8s，开启 **Dynamic Allocation + Shuffle Tracking**，按 Stage 待处理量自动增减 executor；洪峰借 Cluster Autoscaler 扩节点，空闲回收。
- 资源治理：用 K8s namespace/ResourceQuota + Spark 队列做多租户与优先级；数据本地性靠分区键与对象存储/缓存就近读（见 0004）。
- 容错：Spark RDD/Stage 级血缘 + 推测执行，单分区失败自动重算。

## 后果（Consequences）
- 正面：
  - 成熟的 shuffle/聚合与容错，直接解决 Best Server 跨站归并这一最难环节，无需自研。
  - 与 K8s 弹性结合：动态分配让任务能从十几核弹到数百核、空闲秒级回收，与平台其他服务共池提升利用率。
  - PySpark + pybind11 复用 C++ 内核，Map 段保持原生性能；生态成熟（监控 Spark UI、调优经验、Kafka/对象存储连接器现成）。
  - 任务可拆分区，按瓦片本地性调度，减少 DEM/地物重复拉取。
- 负面 / 代价：
  - Spark/JVM 资源开销大：每 executor JVM 常驻数 GB 堆，shuffle 写盘 I/O 重，小任务有秒级~十秒级启动开销，不适合超低延迟交互。
  - JVM ↔ C++（pybind11）跨边界需小心序列化与 GIL，分区粒度与内存需调优避免 OOM。
  - 运维复杂度高：Spark on K8s 调参（executor 规格、shuffle、动态分配阈值）门槛高，需专人维护。
- 缓解：小型/交互任务走轻量路径（直接调内核、不起 Spark）；预热常驻最小 executor 池降冷启动。

## 备选方案（Alternatives）
- 自研分布式调度：可极致贴合栅格分区与数据本地性、无 JVM 开销，但需自建任务分发、shuffle 聚合、容错、弹性、监控——工程量与长期维护成本巨大，且易出隐蔽的一致性/容错 bug，性价比低，故未选。
- Dask：原生 Python、与 numpy/C++ 内核结合更轻、无 JVM 开销，单点 Map 场景很合适；但其 shuffle/大规模聚合成熟度与生态（K8s 弹性、监控、连接器）弱于 Spark，Best Server 这类大 shuffle 在超大规模下稳定性与调优经验不足，故未选作主框架（保留作轻量任务备选）。
- 纯 K8s Job 批处理（无计算框架）：调度简单，但聚合与 shuffle 全靠自己实现，等同自研调度的子集问题，故未选。
