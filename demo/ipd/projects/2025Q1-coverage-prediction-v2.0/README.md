---
title: 5G 覆盖预测引擎 v2.0
phase: null
project: 2025Q1-coverage-prediction-v2.0
status: active
owners: ['@ran-coverage-team']
updated: 2026-05-24
---

# 5G 覆盖预测引擎 v2.0

> 一句话：用 Spark on K8s 分布式计算 + 射线追踪传播模型 + 栅格瓦片化存储，重构覆盖预测引擎，把城区场景预测精度与峰值吞吐拉到生产可用水平。

## 概要
- 目标：在典型城区/密集城区场景下将 RSRP 预测的 RMSE 从 v1 的 8.6 dB 降至 ≤6.0 dB，单任务峰值计算吞吐从 v1 的 12 万栅格/秒提升至 ≥80 万栅格/秒，并支持单任务覆盖 ≥50 万栅格的城市级规划。
- 范围 / 不做：本期交付分布式调度内核、射线追踪传播模型（含 3D 建筑遮挡与多径反射）、瓦片化栅格存储与覆盖预测任务接口；不做室内分布（DAS/小基站室分）建模，不做频率规划与 PCI 优化（沿用规划平台既有模块），不替换 v1 的经验传播模型（保留为低精度快速档）。
- 对应版本：v2.0（见 ../../../VERSIONS.md）

## 阶段产物
- plan/    需求与设计（PRD、SDD、测试策略）
- develop/ 需求特性规格（AR）与接口规格（api-spec）
- verify/  系统 / 性能 / 可靠性验证报告

## 关联
- ADR：../../../decisions/ — 分布式计算框架选型（Spark vs 自研 MPI）、栅格存储格式选型（瓦片 vs 整图）
- API：../../../apis/internal/coverage-prediction/ — 覆盖预测对外接口稳定版沉淀位
- domain：../../../domain/radio-propagation/ — 无线传播模型领域知识
- algorithms：../../../algorithms/coverage/ — 射线追踪与栅格插值算法
