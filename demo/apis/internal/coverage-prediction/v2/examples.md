---
title: coverage-prediction v2 调用示例
tags: [api, example]
status: stable
since: v2.0
updated: 2026-05-24
---

# coverage-prediction v2 调用示例

> 当前生效版本，新接入用本版。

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
  "status": "QUEUED",
  "progress": 0,
  "created_at": "2026-05-24T08:30:00Z",
  "updated_at": "2026-05-24T08:30:00Z"
}
```

## 场景二：查询任务状态（轮询）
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
  "status": "RUNNING",
  "progress": 0.4,
  "created_at": "2026-05-24T08:30:00Z",
  "updated_at": "2026-05-24T08:33:00Z"
}
```

## 场景三：获取结果栅格（任务完成后）
请求：
```
curl "https://api.internal.rannet/planning/coverage/jobs/job_0001/raster" \
  -H "Authorization: Bearer eyJhbGci..."
```
响应：
```
200 OK
{
  "job_id": "job_0001",
  "raster_url": "https://oss.internal.rannet/coverage/job_0001.tif?sig=...",
  "crs": "EPSG:4326",
  "resolution_m": 50,
  "expires_at": "2026-05-24T09:30:00Z"
}
```

## 场景四：获取覆盖统计
请求：
```
curl "https://api.internal.rannet/planning/coverage/jobs/job_0001/statistics" \
  -H "Authorization: Bearer eyJhbGci..."
```
响应：
```
200 OK
{
  "job_id": "job_0001",
  "coverage_rate": 0.92,
  "mean_rsrp_dbm": -95.3,
  "p5_rsrp_dbm": -112.0,
  "mean_sinr_db": 8.7
}
```

## 场景五：批量提交任务
请求：
```
curl -X POST https://api.internal.rannet/planning/coverage/jobs:batchSubmit \
  -H "Authorization: Bearer eyJhbGci..." -H "Content-Type: application/json" \
  -d '{
        "jobs": [
          { "project_id": "proj_000123", "metric": "rsrp", "resolution_m": 50 },
          { "project_id": "proj_000123", "metric": "sinr", "resolution_m": 50 }
        ]
      }'
```
响应：
```
202 Accepted
{
  "accepted": 2,
  "items": [
    { "index": 0, "job_id": "job_0002", "status": "QUEUED", "error": null },
    { "index": 1, "job_id": "job_0003", "status": "QUEUED", "error": null }
  ]
}
```

## 错误处理
常见错误码与含义：
- 400 INVALID_PARAM：必填字段缺失或 `metric` 不在 `rsrp`/`sinr` 中
- 401 UNAUTHORIZED：token 无效/过期
- 404 NOT_FOUND：任务不存在
- 409 CONFLICT：任务尚未完成（status 非 SUCCEEDED），栅格/统计不可用
- 429 TOO_MANY_REQUESTS：提交过于频繁，触发限流

```
409 Conflict
{ "code": "CONFLICT", "message": "job is not SUCCEEDED, result not available" }
```
