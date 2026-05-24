---
title: 站点规划工具 v1.0
phase: null
project: 2024Q4-site-planning-v1.0
status: baseline
owners: ['@ran-planning']
updated: 2026-05-24
---

# 站点规划工具 v1.0

> 一句话：面向 4G/5G 无线网络规划，将人工选址流程升级为自动站址选择 + 共址分析 + 天线配置建议 + 成果导出的一体化工具，把单网格选址周期从数天压缩到分钟级。

## 概要
- 目标：以候选栅格的覆盖、容量、地形与共址条件为输入，自动产出可落地的站址布局与天线工参建议，将规划工程师的选址工作量降低 60% 以上，共址命中率提升到 30% 以上。
- 范围 / 不做：
  - 做——自动站址选择、共址（与现网及第三方铁塔资源）分析、天线方位角/下倾角/挂高建议、规划成果（站表/工参表/覆盖图层）导出。
  - 不做——射频精细仿真（沿用现有 RF 仿真平台）、传输承载规划、工程施工排期、站点造价精算。
- 对应版本：v1.0（见 ../../../VERSIONS.md）

## 阶段产物
- plan/    需求与设计：prd.md（产品需求）、sdd.md（总体设计）、test-strategy.md（测试策略）
- develop/ 需求特性规格与接口规格：ar/site-planning-ar.md、api-spec/site-planning-spec.md
- verify/  验证报告：system-test.md、performance-test.md、reliability-test.md

## 关联
- decisions/：选址优化采用贪心 + 局部搜索而非整数规划的取舍
- apis/internal/：站点规划接口沉淀（验收后由 develop/api-spec/ 迁出）
- domain/：无线覆盖与共址领域知识
