---
title: sites v2 调用示例
tags: [api, example]
status: stable
since: v2.0
updated: 2026-05-24
---

# sites v2 调用示例

> 当前生效版本，新接入用本版。

## 场景一：创建站点（含小区）
请求：
```
curl -X POST https://api.internal.rannet/planning/sites/sites \
  -H "Authorization: Bearer eyJhbGci..." -H "Content-Type: application/json" \
  -d '{
        "project_id": "proj_000123",
        "name": "南山科技园-01",
        "longitude": 113.9456,
        "latitude": 22.5412,
        "cells": [
          { "cell_id": "cell_0001A", "band": "n78", "pci": 123, "azimuth_deg": 120, "e_tilt_deg": 6, "m_tilt_deg": 2, "tx_power_dbm": 43.0 }
        ]
      }'
```
响应：
```
201 Created
{
  "site_id": "site_00001",
  "project_id": "proj_000123",
  "name": "南山科技园-01",
  "longitude": 113.9456,
  "latitude": 22.5412,
  "cells": [
    { "cell_id": "cell_0001A", "band": "n78", "pci": 123, "azimuth_deg": 120, "e_tilt_deg": 6, "m_tilt_deg": 2, "tx_power_dbm": 43.0 }
  ],
  "created_at": "2026-05-24T08:20:00Z",
  "updated_at": "2026-05-24T08:20:00Z"
}
```

## 场景二：游标分页查询站点列表（cursor 分页）
请求：
```
curl "https://api.internal.rannet/planning/sites/sites?project_id=proj_000123&limit=20" \
  -H "Authorization: Bearer eyJhbGci..."
```
响应：
```
200 OK
{
  "items": [
    { "site_id": "site_00001", "project_id": "proj_000123", "name": "南山科技园-01", "longitude": 113.9456, "latitude": 22.5412, "cells": [], "created_at": "2026-05-24T08:20:00Z", "updated_at": "2026-05-24T08:20:00Z" }
  ],
  "next_cursor": "eyJvZmZzZXQiOjIwfQ=="
}
```

## 场景三：更新小区下倾角
请求：
```
curl -X PUT https://api.internal.rannet/planning/sites/sites/site_00001 \
  -H "Authorization: Bearer eyJhbGci..." -H "Content-Type: application/json" \
  -d '{
        "project_id": "proj_000123",
        "name": "南山科技园-01",
        "longitude": 113.9456,
        "latitude": 22.5412,
        "cells": [
          { "cell_id": "cell_0001A", "band": "n78", "pci": 123, "azimuth_deg": 120, "e_tilt_deg": 8, "m_tilt_deg": 0, "tx_power_dbm": 43.0 }
        ]
      }'
```
响应：
```
200 OK
{ "site_id": "site_00001", "updated_at": "2026-05-24T11:00:00Z" }
```

## 场景四：批量导入站点
请求：
```
curl -X POST https://api.internal.rannet/planning/sites/sites:batchImport \
  -H "Authorization: Bearer eyJhbGci..." -H "Content-Type: application/json" \
  -d '{
        "project_id": "proj_000123",
        "sites": [
          { "project_id": "proj_000123", "name": "南山科技园-02", "longitude": 113.95, "latitude": 22.54, "cells": [ { "cell_id": "cell_0002A", "band": "n78", "pci": 200, "azimuth_deg": 0, "e_tilt_deg": 6, "m_tilt_deg": 0, "tx_power_dbm": 43.0 } ] },
          { "project_id": "proj_000123", "name": "南山科技园-03", "longitude": 113.96, "latitude": 22.55, "cells": [] },
          { "project_id": "proj_000123", "name": "南山科技园-02", "longitude": 113.95, "latitude": 22.54, "cells": [] }
        ]
      }'
```
响应（第 3 条因站点名重复失败，部分成功仍返回 200）：
```
200 OK
{
  "succeeded": 2,
  "failed": 1,
  "results": [
    { "index": 0, "status": "created", "site_id": "site_00002", "error": null },
    { "index": 1, "status": "created", "site_id": "site_00003", "error": null },
    { "index": 2, "status": "failed", "site_id": null, "error": "site name already exists in project" }
  ]
}
```

## 错误处理
常见错误码与含义：
- 400 INVALID_PARAM：必填字段缺失，或 `pci` 超出 0..1007、`azimuth_deg` 超出 0..360
- 401 UNAUTHORIZED：token 无效/过期
- 404 NOT_FOUND：站点不存在
- 409 CONFLICT：站点名在工程内重复
- 429 TOO_MANY_REQUESTS：批量导入触发限流，需退避重试

```
429 Too Many Requests
{ "code": "TOO_MANY_REQUESTS", "message": "batch import rate limit exceeded, retry after 5s" }
```
