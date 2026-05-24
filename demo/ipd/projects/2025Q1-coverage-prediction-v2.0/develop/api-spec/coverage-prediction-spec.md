---
title: 覆盖预测任务 接口规格（项目期）
phase: develop
project: 2025Q1-coverage-prediction-v2.0
tags: [api, spec]
status: stable
owners: ['@ran-coverage-team']
updated: 2026-05-24
---

# 覆盖预测任务 接口规格（项目期）

> 一句话：覆盖预测引擎 v2.0 对外的任务创建/查询/取消/结果拉取 REST 接口契约。

## 接口清单
| 方法 | 路径 | 用途 |
|---|---|---|
| POST | /v2/coverage/jobs | 创建覆盖预测任务，幂等返回任务号 |
| GET | /v2/coverage/jobs/{id} | 查询任务状态与进度 |
| POST | /v2/coverage/jobs/{id}:cancel | 取消运行中的任务 |
| GET | /v2/coverage/jobs/{id}/tiles | 按地理视窗拉取瓦片结果 |

## 详情

`POST /v2/coverage/jobs`
- 入参(body)：
  ```json
  {
    "idempotency_key": "string，必填，幂等键",
    "region": { "bbox": [minLon, minLat, maxLon, maxLat], "resolution_m": 2.5 },
    "sectors": [
      { "sector_id": "s-001", "lon": 121.47, "lat": 31.23, "height_m": 30,
        "band_mhz": 3500, "tx_power_dbm": 49, "azimuth_deg": 0, "tilt_deg": 6,
        "antenna_pattern_id": "ap-65deg-18dbi" }
    ],
    "model": { "type": "raytrace", "max_reflections": 2, "ray_density": "high", "diffraction": true }
  }
  ```
- 出参：`202 { "job_id": "job-7f3a", "status": "queued", "total_partitions": 1024 }`
- 错误码：`400` 参数非法（如 bbox 越界、resolution_m ≤0、sectors 为空）；`409` 幂等键已存在且参数不一致；`422` 场景数据未就绪（region 无对应预处理数据）；`429` 任务并发超额限流。

`GET /v2/coverage/jobs/{id}`
- 出参：`200 { "job_id", "status": "queued|running|succeeded|failed|canceled", "progress": { "done_partitions": 768, "total_partitions": 1024 }, "engine_version": "v2.0.0", "started_at", "finished_at", "error": null }`
- 错误码：`404` 任务不存在。

`POST /v2/coverage/jobs/{id}:cancel`
- 出参：`200 { "job_id", "status": "canceled" }`
- 语义：仅 queued/running 可取消，已计算的分片结果保留（可被续算复用）。
- 错误码：`404` 任务不存在；`409` 任务已处于终态（succeeded/failed/canceled），不可取消。

`GET /v2/coverage/jobs/{id}/tiles`
- 入参(query)：`bbox=minLon,minLat,maxLon,maxLat`（必填，限定视窗）；`metric=rsrp|sinr|coverage`（默认 rsrp）；`format=grid_json|png`（默认 grid_json）。
- 出参：`200`，`grid_json` 返回 `{ "metric", "bbox", "resolution_m", "matrix": [[...]], "uncomputed_mask": [[...]] }`；`png` 返回渲染好的热力瓦片图。
- 错误码：`404` 任务不存在；`409` 任务未完成（结果不完整，可加 `?partial=true` 拉取已算部分）；`416` 视窗超出 region 范围。

## 设计 / 变更记录
- 任务创建用幂等键放 body 而非 header——批量调度方（夜间全网重算）便于在请求体内携带业务批次上下文，幂等键与参数指纹联合判重；详见 ../../../../decisions/。
- 取消语义保留已算分片而非整体回滚——配合特性1 的断点续算，取消后可低成本恢复，避免算力浪费。
- 结果拉取采用视窗 + 瓦片按需返回而非整图导出——大结果集（城市级数十 GB）整图传输不可行，视窗化契合前端热力图渐进加载；`partial=true` 支持任务运行中预览。
- 取消接口采用 `:cancel` 动作式路径而非 `DELETE`——任务为可恢复资源，删除语义不准确，动作式更贴合状态机语义。
