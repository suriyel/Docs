---
title: 5G 覆盖预测引擎 v2.0 总体设计
phase: plan
project: 2025Q1-coverage-prediction-v2.0
tags: [sdd, design]
status: stable
owners: ['@ran-coverage-team']
updated: 2026-05-24
related:
  - prd.md
  - ../develop/ar/
---

# 5G 覆盖预测引擎 v2.0 总体设计（SDD）

> 一句话：以 Spark on K8s 把覆盖预测拆成栅格分片并行计算，每个分片用射线追踪内核求解传播损耗，结果按瓦片写入对象存储，实现高精度、可水平扩展、可复现的城市级覆盖预测。

## 方案概述

整体思路是把"一座城市的覆盖预测"建模为对海量栅格点的可并行计算：先将规划区域按地理网格切成互不重叠的分片（partition），由 Spark on K8s 调度到大量执行器上并行处理；每个分片内对每个栅格点，由射线追踪传播内核结合 3D 建筑模型、地形 DEM 与天线方向图，计算来自候选扇区的接收功率，聚合为 RSRP/SINR/覆盖标记；分片结果以 256×256 瓦片为单位编码后写入对象存储，并登记到瓦片索引，供视窗化按需读取。计算与存储解耦使引擎可随集群规模线性扩展，瓦片化使大结果集"算一次、随处可读"，版本指纹与确定性分片保证可复现与断点续算。

## 架构

- 组件与职责：
  - coverage-api（任务网关）：接收任务创建/查询/取消/结果请求，做幂等与鉴权，将任务落库并提交至调度器。
  - job-scheduler（调度内核）：基于工参与规划区域生成栅格分片计划（含分片几何、候选扇区裁剪、模型档位），向 Spark on K8s 提交 Driver，管理任务生命周期与断点续算位点。
  - spark-driver / executor（计算层，Spark on K8s）：Driver 广播扇区工参与场景数据句柄，按分片调度 task；executor 内嵌 ray-tracing-kernel 执行逐栅格计算。
  - ray-tracing-kernel（传播内核）：射线发射—求交—反射/绕射—合并多径，输出每栅格路径损耗；内核为可替换策略，另含 empirical-kernel（经验模型快速档）。
  - scene-store（场景数据）：3D 建筑矢量、地形 DEM、地物分类的预处理与空间索引（R-tree/瓦片化），供 executor 只读拉取。
  - tile-store（结果存储）：栅格结果按瓦片编码（zstd 压缩）写入对象存储 S3，tile-index 记录 task→瓦片→版本映射。
  - result-reader：按地理视窗解析需读瓦片、并行拉取与拼接，供前端热力图与报表。
- 数据流：client → coverage-api → job-scheduler → spark-driver →(分片) executor[ray-tracing-kernel + scene-store] → tile-store(+tile-index)；读取侧 client → coverage-api → result-reader → tile-store。
- 边界：对象存储、K8s、Spark Operator 为平台外部依赖，分别经 tile-store、k8s-client、spark-submit 封装；scene-store 的原始 GIS 数据由数据治理流水线离线生产，本引擎只读消费。

## 关键设计点

- 分布式框架选 Spark on K8s 而非自研 MPI/Ray（重大取舍 → ../../../decisions/）：复用成熟的弹性调度、Shuffle 与故障恢复，按需扩缩执行器，避免自研容错；代价是单 task 启动开销，故用"粗分片+内核内细并行"摊薄。
- 栅格分片采用确定性几何切分（按 Morton/Z-order 编码分片 ID）而非随机分区：保证相同输入产出相同分片与相同结果，支撑可复现与按分片粒度的断点续算。
- 射线追踪精度档可配（最大反射次数、射线密度、绕射开关）：在精度与算力间权衡；默认 2 次反射 + UTD 绕射，快速预筛切经验模型档。
- 结果按 256×256 瓦片化存储而非整图大文件（重大取舍 → ../../../decisions/）：写入可分片并发、读取可视窗按需，单瓦片更新不必重写整图；代价是海量小对象，用瓦片打包与索引缓解。
- 候选扇区空间裁剪：每分片仅计算其半径内可能贡献信号的扇区（按最大作用距离 + 方位角扇形过滤），将每栅格的扇区计算量从全网降到个位数量级。

## 接口

- 涉及接口见 ../develop/api-spec/：新增 `POST /v2/coverage/jobs`（创建预测任务）、`GET /v2/coverage/jobs/{id}`（查询状态/进度）、`POST /v2/coverage/jobs/{id}:cancel`（取消）、`GET /v2/coverage/jobs/{id}/tiles`（按视窗拉取瓦片结果）。
- 特性级输入输出与实现模块映射见 ../develop/ar/coverage-prediction-ar.md。

## 风险与依赖

- 依赖 K8s 集群算力与对象存储吞吐：执行器并发受集群配额制约，大任务并发写瓦片可能压满存储带宽，需对单任务执行器数与写并发限流。
- 射线追踪算力开销大：高密度射线 + 多反射在密集城区会显著拉长 task 时长，存在长尾分片拖慢整体；以分片粒度自适应（按建筑密度调射线密度）+ 推测执行缓解。
- 场景数据质量依赖外部 GIS 流水线：建筑高度/轮廓缺失会直接劣化精度，需在 scene-store 预处理阶段做完整性校验与缺失回退（缺建筑区域降级经验模型）。
- 结果集体量大：城市级瓦片可达数十 GB，需配生命周期与冷热分层，避免对象存储成本失控。
