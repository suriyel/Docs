---
title: projects v2 调用示例
tags: [api, example]
status: stable
since: v2.0
updated: 2026-05-24
---

# projects v2 调用示例

> 当前生效版本，新接入用本版。

## 场景一：创建规划工程
请求：
```
curl -X POST https://api.internal.rannet/planning/projects/projects \
  -H "Authorization: Bearer eyJhbGci..." -H "Content-Type: application/json" \
  -d '{
        "name": "深圳南山外场试点",
        "region": "深圳市南山区",
        "radio_tech": "NR",
        "coord_sys": "EPSG:4326"
      }'
```
响应：
```
201 Created
{
  "project_id": "proj_000123",
  "name": "深圳南山外场试点",
  "region": "深圳市南山区",
  "radio_tech": "NR",
  "coord_sys": "EPSG:4326",
  "site_count": 0,
  "created_at": "2026-05-24T08:12:00Z",
  "updated_at": "2026-05-24T08:12:00Z"
}
```

## 场景二：游标分页查询（cursor 分页）
请求：
```
curl "https://api.internal.rannet/planning/projects/projects?limit=20&radio_tech=NR" \
  -H "Authorization: Bearer eyJhbGci..."
```
响应：
```
200 OK
{
  "items": [
    { "project_id": "proj_000123", "name": "深圳南山外场试点", "region": "深圳市南山区", "radio_tech": "NR", "coord_sys": "EPSG:4326", "site_count": 128, "created_at": "2026-05-24T08:12:00Z", "updated_at": "2026-05-24T09:00:00Z" }
  ],
  "next_cursor": "eyJvZmZzZXQiOjIwfQ=="
}
```
翻下一页：
```
curl "https://api.internal.rannet/planning/projects/projects?limit=20&cursor=eyJvZmZzZXQiOjIwfQ==" \
  -H "Authorization: Bearer eyJhbGci..."
```

## 场景三：克隆工程
请求：
```
curl -X POST https://api.internal.rannet/planning/projects/projects/proj_000123/clone \
  -H "Authorization: Bearer eyJhbGci..." -H "Content-Type: application/json" \
  -d '{ "new_name": "深圳南山外场试点-副本", "include_sites": true }'
```
响应：
```
201 Created
{
  "project_id": "proj_000456",
  "name": "深圳南山外场试点-副本",
  "region": "深圳市南山区",
  "radio_tech": "NR",
  "coord_sys": "EPSG:4326",
  "site_count": 128,
  "created_at": "2026-05-24T10:00:00Z",
  "updated_at": "2026-05-24T10:00:00Z"
}
```

## 场景四：批量删除工程
请求：
```
curl -X POST https://api.internal.rannet/planning/projects/projects:batchDelete \
  -H "Authorization: Bearer eyJhbGci..." -H "Content-Type: application/json" \
  -d '{ "project_ids": ["proj_000123", "proj_000999"] }'
```
响应：
```
200 OK
{
  "deleted": ["proj_000123"],
  "not_found": ["proj_000999"]
}
```

## 错误处理
常见错误码与含义：
- 400 INVALID_PARAM：必填字段缺失或 `radio_tech`/`coord_sys` 取值非法
- 401 UNAUTHORIZED：token 无效/过期
- 404 NOT_FOUND：工程不存在
- 409 CONFLICT：同区域内工程名重复

```
400 Bad Request
{ "code": "INVALID_PARAM", "message": "field radio_tech must be one of [LTE, NR]" }
```
