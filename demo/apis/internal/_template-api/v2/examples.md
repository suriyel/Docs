---
title: <api> v2 调用示例
tags: [api, example]
status: draft
since: v2.0
updated: <YYYY-MM-DD>
---

# <api> v2 调用示例

> 当前生效版本，新接入用本版。

<!-- 填写说明：每个典型场景给「请求 + 响应」成对示例；末尾列常见错误。
     填写后删除所有 <!-- 指引 -->、<...> 占位与「例：」说明。 -->

## <场景一：创建资源>
请求：
```
curl -X POST https://<host>/<api>/<resource> \
  -H "Authorization: Bearer <token>" -H "Content-Type: application/json" \
  -d '{ "<字段>": "<值>" }'
```
响应：
```
201 Created
{ "id": "r_123", "<字段>": "<值>" }
```

## <场景二：分页查询>
请求：
```
curl "https://<host>/<api>/<resource>?page=1&size=20" -H "Authorization: Bearer <token>"
```
响应：
```
200 OK
{ "total": 57, "items": [ { "id": "r_123" } ] }
```

## 错误处理
<!-- 常见错误码与含义 + 一个错误响应示例。 -->
<...>
例：
- 400 INVALID_PARAM：必填字段缺失
- 401 UNAUTHORIZED：token 无效/过期
- 409 CONFLICT：唯一键冲突
```
400 Bad Request
{ "code": "INVALID_PARAM", "message": "field <x> is required" }
```
