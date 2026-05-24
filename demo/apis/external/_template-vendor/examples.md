---
title: <vendor> 调用示例
tags: [api, external, example]
status: draft
updated: <YYYY-MM-DD>
---

# <vendor> 调用示例

<!-- 填写说明：给「成功 + 失败」两类示例，含我方关心的字段与错误处理。
     填写后删除所有 <!-- 指引 -->、<...> 占位与「例：」说明。 -->

## <场景：正常调用>
请求：
```
例：
POST https://<vendor-host>/sms/send
{ "phone": "138****0000", "template": "T01", "params": {"code":"1234"}, "request_id": "req_001" }
```
响应：
```
例：
200 { "request_id": "req_001", "status": "accepted", "biz_id": "b_789" }
```

## <场景：失败 / 限流>
响应：
```
例：
429 { "error": "RATE_LIMITED", "message": "qps exceeded" }
```
处理：<我方如何应对，如退避重试 / 降级>
例：指数退避重试，最多 2 次；仍失败则记录待对账。
