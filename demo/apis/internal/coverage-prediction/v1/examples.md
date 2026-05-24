---
title: coverage-prediction v1 调用示例
tags: [api, example]
status: deprecated
since: v1.0
updated: 2026-05-24
---

# coverage-prediction v1 调用示例

> 兼容期版本示例，仅供存量调用方参考；新接入请用 v2。v1 将于 2026-09-01 下线。

## 场景一：提交覆盖预测任务
请求：
```
curl -X POST https://api.internal.rannet/planning/coverage/jobs \
  -H "Authorization: Bearer eyJhbGci..." -H "Content-Type: application/json" \
  -d '{ "project_id": "proj_000123", "metric": "rsrp", "resolution_m": 50 }'
```
响应：
```
202 Accepted
{
  "job_id": "job_0001",
  "project_id": "proj_000123",
  "metric": "rsrp",
  "resolution_m": 50,
  "status": "排队中",
  "created_at": "2026-05-24T08:30:00Z"
}
```

## 场景二：查询任务状态
请求：
```
curl "https://api.internal.rannet/planning/coverage/jobs/job_0001" \
  -H "Authorization: Bearer eyJhbGci..."
```
响应：
```
200 OK
{
  "job_id": "job_0001",
  "project_id": "proj_000123",
  "metric": "rsrp",
  "resolution_m": 50,
  "status": "运行中",
  "created_at": "2026-05-24T08:30:00Z"
}
```

## 场景三：获取预测结果（单端点）
请求：
```
curl "https://api.internal.rannet/planning/coverage/jobs/job_0001/result" \
  -H "Authorization: Bearer eyJhbGci..."
```
响应：
```
200 OK
{
  "job_id": "job_0001",
  "raster_url": "https://oss.internal.rannet/coverage/job_0001.tif",
  "coverage_rate": 0.92,
  "mean_rsrp_dbm": -95.3
}
```

## 错误处理
常见错误码：
- 400：参数非法（如 `metric` 不在 `rsrp`/`sinr` 中）
- 401：token 无效/过期
- 404：任务不存在
- 409：任务尚未完成，结果不可用

```
409 Conflict
{ "error": "job not finished yet" }
```

> 迁移到 v2 的差异（cursor 分页、result 拆为 raster+statistics、status 改英文枚举、批量提交）见 ../CHANGELOG.md。
