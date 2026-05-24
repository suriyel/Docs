---
title: 站点规划 接口规格（项目期）
phase: develop
project: 2024Q4-site-planning-v1.0
tags: [api, spec]
status: stable
owners: ['@ran-planning']
updated: 2026-05-24
---

# 站点规划 接口规格（项目期）

> 一句话：站点规划工具对外提供的任务提交、状态查询、微调重算与成果导出四个接口契约。

## 接口清单
| 方法 | 路径 | 用途 |
|---|---|---|
| POST | /planning/tasks | 提交网格选址任务，返回任务号 |
| GET | /planning/tasks/{id} | 查询任务状态与选址结果 |
| POST | /planning/tasks/{id}/recompute | 锁定/排除候选点后重算 |
| GET | /planning/tasks/{id}/export | 导出规划成果（站表/工参表/覆盖图层） |

## 详情

`POST /planning/tasks`
- 入参(body)：`{ grid_id, demand_grids:[{cell_id, lon, lat, traffic_weight}], candidates:[{cand_id, lon, lat, max_height, ownership}], params:{ coverage_threshold, cell_capacity, colocation_weight } }`
- 出参：`202 { task_id, status:"queued" }`
- 错误码：`400` 参数非法（栅格/候选清单为空、门限越界）；`409` 同 grid_id 任务进行中；`429` 任务队列限流。

`GET /planning/tasks/{id}`
- 出参（完成时）：`200 { task_id, status:"succeeded", result:{ selected_sites:[{cand_id, lon, lat, colocation_type, covered_cells}], metrics:{ coverage_rate, site_count, colocation_rate }, uncovered_cells:[cell_id], antenna_advice:[{cand_id, sectors:[{azimuth, downtilt, height}]}] }, data_baseline:"2026-04-30" }`
- 出参（进行中）：`200 { task_id, status:"running", progress }`
- 错误码：`404` 任务不存在。

`POST /planning/tasks/{id}/recompute`
- 入参(body)：`{ lock_sites:[cand_id], exclude_candidates:[cand_id] }`
- 出参：`202 { task_id, status:"queued", recompute:true }`
- 错误码：`404` 任务不存在；`409` 原任务未完成无法重算；`400` 锁定与排除集合冲突。

`GET /planning/tasks/{id}/export`
- 入参(query)：`format=site_table|antenna_table|coverage_layer`（缺省返回三者打包 zip）
- 出参：`200` 文件流（CSV / GeoJSON / zip），表头含 grid_id、coverage_rate、colocation_rate、data_baseline。
- 错误码：`404` 任务不存在；`409` 方案未定稿不可导出。

## 设计 / 变更记录
- 共址权重 `colocation_weight` 放在任务参数而非全局配置——不同网格的塔租与共址策略不同，按任务可调更灵活。
- 任务采用异步提交 + 轮询查询而非同步返回——选址为分钟级长任务，异步化避免连接长占用并支持并发排队。
- 重算走独立 recompute 接口并复用原任务的覆盖矩阵——锁定/排除只需增量重解，重算控制在 1 分钟内，避免全量重算。
- 导出在响应表头标注 data_baseline——明示共址判定所用资源库基准日，便于下游识别数据新鲜度。
