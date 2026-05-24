---
title: sites v1 调用示例
tags: [api, example]
status: deprecated
since: v1.0
updated: 2026-05-24
---

# sites v1 调用示例

> 兼容期版本示例，仅供存量调用方参考；新接入请用 v2。v1 将于 2026-09-01 下线。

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
          { "cell_id": "cell_0001A", "freq": "3500MHz", "pci": 123, "azimuth_deg": 120, "downtilt_deg": 6, "tx_power_dbm": 43.0 }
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
    { "cell_id": "cell_0001A", "freq": "3500MHz", "pci": 123, "azimuth_deg": 120, "downtilt_deg": 6, "tx_power_dbm": 43.0 }
  ],
  "created_at": "2026-05-24T08:20:00Z"
}
```

## 场景二：分页查询站点列表（page/size）
请求：
```
curl "https://api.internal.rannet/planning/sites/sites?project_id=proj_000123&page=1&size=20" \
  -H "Authorization: Bearer eyJhbGci..."
```
响应：
```
200 OK
{
  "total": 128,
  "page": 1,
  "size": 20,
  "items": [
    { "site_id": "site_00001", "project_id": "proj_000123", "name": "南山科技园-01", "longitude": 113.9456, "latitude": 22.5412, "cells": [], "created_at": "2026-05-24T08:20:00Z" }
  ]
}
```

## 场景三：删除站点
请求：
```
curl -X DELETE https://api.internal.rannet/planning/sites/sites/site_00001 \
  -H "Authorization: Bearer eyJhbGci..."
```
响应：
```
204 No Content
```

## 错误处理
常见错误码：
- 400：参数非法（如 `pci` 超出 0..1007 范围）
- 401：token 无效/过期
- 404：站点不存在
- 409：站点编号在工程内重复

```
409 Conflict
{ "error": "site name already exists in project" }
```

> 迁移到 v2 的差异（cursor 分页、`freq`→`band`、`downtilt_deg` 拆为电/机械下倾、批量导入）见 ../CHANGELOG.md。
