---
title: 新增覆盖指标套路
scenario: add-coverage-metric
tags: [playbook]
status: stable
owners: ['@ran-planning']
updated: 2026-05-24
---

# 新增覆盖指标套路

> 一句话：在覆盖预测里新增一个 KPI 指标，从领域口径定义、计算内核出值、结果栅格/统计落盘、API 暴露到前端展示全链路接入。

## 适用场景

需要在覆盖预测产出里新增一类逐栅格指标时用，例如新增 RSRQ 专题图、边缘覆盖率（某分位 RSRP）、MOD3 重叠干扰指标，或某自定义质量 KPI。指标需能在栅格化预测流水里逐栅格算出，并以栅格图 + 统计两种形态对外。

不适用：仅调整已有指标的判定门限（改配置即可，走 ../config-adaptation/overview.md）；只在前端做已有指标的换色/重渲染（不涉及内核与 API）。

## 步骤

1. [ ] 定领域口径（先定义后实现）：在 `../../domain/coverage-planning/` 明确该指标的定义、单位、典型取值范围与判定门限——若属于已有指标族（以新增 RSRQ 专题为例），补进 `coverage-metrics.md`（RSRP/RSRQ/SINR 同类）；若是新一类，另建一篇指标文档并在 `coverage-planning/overview.md` 的「本场景文档」清单登记。口径必须可验证，是下游计算与统计的唯一基准。

2. [ ] 对齐算法上游：通读 `../../algorithms/coverage-prediction/overview.md` 与 `rasterization.md`，确认指标在 `rasterize` 流水里的计算位点——是逐栅格在 `compute_rsrp` 阶段产出（如 RSRP 派生量），还是在 SINR/best-server 之后聚合（如重叠度、边缘覆盖率）。dBm/mW 域不可混加，dB 域做加减、功率求和先转 mW（见 `rsrp-computation.md` 与 `sinr-interference.md`）。

3. [ ] 实现计算内核出值：在覆盖预测内核 `kernel/coverage/metrics/` 新增指标源文件（如 `rsrq.cpp`），实现指标计算并接进栅格化流水（在 `kernel/coverage/Rasterizer.cpp` 的瓦片求值循环里按第 2 步位点调用），使其与 RSRP/SINR 矩阵对齐输出。新增算法文档 `../../algorithms/coverage-prediction/rsrq-computation.md`（照 `rsrp-computation.md` 写输入输出/思路/复杂度/边界），并登记进 `coverage-prediction/overview.md` 清单。

4. [ ] 产结果栅格与统计：让流水把新指标输出为对齐的 GeoTIFF 栅格瓦片（与 RSRP/SINR 同坐标系、同分辨率），并在统计聚合模块算出对应汇总量（如覆盖率、均值、5% 分位）。栅格瓦片落盘走对象存储/GDAL（不入库 PostGIS raster，遵循 `../../architecture/third-party-usage/postgis.md` 的栅格取点约束）。

5. [ ] API 暴露：在 `../../apis/internal/coverage-prediction/` 的当前生效版本 v2 契约里扩展——把指标值加入提交任务的 `metric` 枚举（`JobCreate.metric` 与 `Job.metric`，现为 `[rsrp, sinr]`），并在 `Statistics` schema 增加对应统计字段；栅格仍走既有 `GET /jobs/{job_id}/raster`。先改 `v2/spec.openapi.yaml` 契约与 `v2/examples.md` 示例，再实现 controller/service，入参校验见 `../../rules/security.md`。属新增枚举值/可选字段，向后兼容，不必升大版本。

6. [ ] 前端展示：在覆盖预测专题图前端新增该指标图层——配色带与门限分档对齐第 1 步领域口径（如 RSRP 门限 -85/-105/-110 dBm 分档），图例标注单位；在任务结果面板展示第 4 步的统计汇总量。指标选择项与 API 的 `metric` 枚举保持一致。

7. [ ] 补测试与变更登记：按 `../../rules/testing.md` 加内核指标单测（取已知输入比对手算值、校验与 RSRP/SINR 栅格对齐）与 API 契约测试（新枚举值、新统计字段）；在 `apis/internal/coverage-prediction/CHANGELOG.md` 记录新增指标这一行为，破坏性变更（如有）另起 ADR 见 `../../decisions/`。

## 检查清单

- [ ] 领域口径已定（单位/范围/门限），登记进 coverage-planning 文档清单。
- [ ] 计算位点与上游一致，dBm/mW 域不混加；算法文档已建并登记进 coverage-prediction/overview.md。
- [ ] 内核出值接进栅格化流水，输出与 RSRP/SINR 矩阵对齐。
- [ ] 结果栅格为对齐 GeoTIFF（走 GDAL/对象存储，不入 PostGIS raster），统计汇总量已产出。
- [ ] v2 契约的 `metric` 枚举与 `Statistics` 字段已扩展，examples 更新，controller/service 实现并校验入参。
- [ ] 前端图层配色/门限对齐领域口径，统计面板展示，指标选项与 API 枚举一致。
- [ ] 内核单测与 API 契约测试通过；CHANGELOG/ADR 已记，`check_docs.py` 无 ERROR。
