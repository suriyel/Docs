---
title: projects v1 调用示例
tags: [api, example]
status: deprecated
since: v1.0
updated: 2026-05-24
---

# projects v1 调用示例

> 兼容期版本示例，仅供存量调用方参考；新接入请用 v2。v1 将于 2026-09-01 下线。

## 场景一：创建规划工程
请求：
```
curl -X POST https://api.internal.rannet/planning/projects/projects \
  -H "Authorization: Bearer eyJhbGci..." -H "Content-Type: application/json" \
  -d '{
        "name": "深圳南山外场试点",
        "region": "深圳市南山区",
        "proj_type": "nr",
        "coord_sys": "WGS84"
      }'
```
响应：
```
201 Created
{
  "project_id": "proj_000123",
  "name": "深圳南山外场试点",
  "region": "深圳市南山区",
  "proj_type": "nr",
  "coord_sys": "WGS84",
  "created_at": "2026-05-24T08:12:00Z"
}
```

## 场景二：分页查询工程列表（page/size）
请求：
```
curl "https://api.internal.rannet/planning/projects/projects?page=1&size=20&proj_type=nr" \
  -H "Authorization: Bearer eyJhbGci..."
```
响应：
```
200 OK
{
  "total": 57,
  "page": 1,
  "size": 20,
  "items": [
    { "project_id": "proj_000123", "name": "深圳南山外场试点", "region": "深圳市南山区", "proj_type": "nr", "coord_sys": "WGS84", "created_at": "2026-05-24T08:12:00Z" }
  ]
}
```

## 场景三：删除单个工程
请求：
```
curl -X DELETE https://api.internal.rannet/planning/projects/projects/proj_000123 \
  -H "Authorization: Bearer eyJhbGci..."
```
响应：
```
204 No Content
```

## 错误处理
常见错误码：
- 400：参数非法（如 `proj_type` 不在 `lte`/`nr` 中）
- 401：token 无效/过期
- 404：工程不存在
- 409：同区域内工程名重复

```
409 Conflict
{ "error": "project name already exists in region" }
```

> 迁移到 v2 的差异（cursor 分页、`proj_type`→`radio_tech`、`coord_sys` EPSG 枚举、批量删除）见 ../CHANGELOG.md。
