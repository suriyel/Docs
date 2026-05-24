---
title: <api> v1 调用示例
tags: [api, example]
status: deprecated
since: v1.0
updated: <YYYY-MM-DD>
---

# <api> v1 调用示例

> 兼容期版本示例，仅供存量调用方参考；新接入请用 v2。

<!-- 填写说明：保持与 v2 同结构，便于存量方对比迁移；不再扩充新场景。
     填写后删除所有 <!-- 指引 -->、<...> 占位。 -->

## <场景：查询资源>
请求：
```
curl "https://<host>/<api>/<resource>/<id>" -H "Authorization: Bearer <token>"
```
响应：
```
200 OK
{ "id": "r_123", "<v1 字段>": "<值>" }
```

> 迁移到 v2 的差异见 ../CHANGELOG.md。
