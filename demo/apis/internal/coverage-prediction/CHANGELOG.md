# coverage-prediction API CHANGELOG

> 版本演进 + 兼容期 + 下线计划。调用方先读这里，确认该用哪个版本。

## 当前生效
- v2 — 覆盖预测任务：提交预测任务、查询任务状态、获取结果栅格与统计；任务列表改 cursor，结果拆为「栅格」与「统计」两个端点，新增批量提交。

## 版本历史
| 版本 | 状态 | 生效日期 | 兼容期至 | 重大变更 |
|---|---|---|---|---|
| v2 | current | 2026-03-01 | — | 任务列表分页改 cursor；`/jobs/{id}/result` 单端点拆为 `/jobs/{id}/raster` 与 `/jobs/{id}/statistics`；字段 `status` 取值由中文改为枚举大写英文；新增 `POST /jobs:batchSubmit` 批量提交 |
| v1 | deprecated | 2025-06-01 | 2026-09-01 | 初版：page/size 分页，单一 result 端点同时返回栅格 URL 与统计 |

## 下线计划
- v1：2026-09-01 停止服务。迁移要点：
  - 任务列表分页 `page`/`size` → `cursor`/`limit`；
  - 结果获取从 `GET /jobs/{id}/result` 改为 `GET /jobs/{id}/raster`（栅格下载）+ `GET /jobs/{id}/statistics`（覆盖率统计）；
  - 任务状态 `status` 由中文（`排队中`/`运行中`/`完成`/`失败`）改为枚举（`QUEUED`/`RUNNING`/`SUCCEEDED`/`FAILED`）；
  - 批量提交从「循环单提」改用 `POST /jobs:batchSubmit`。
  - 破坏性变更记录见 ../../../decisions/0009-coverage-prediction-api-v2.md（如适用）。
