---
title: OMC 工参导入接口调用示例
tags: [api, external, omc-import]
status: stable
updated: 2026-05-24
---

# OMC 工参导入接口调用示例

本页给出令牌获取、增量工参拉取的正常调用，以及鉴权失败/限流的处理示例，含真实 URL、请求头、JSON 与 curl。

## 正常调用：获取令牌 + 增量拉取工参

第一步，OAuth2 客户端凭据换取 access_token：

```bash
curl -s -X POST "https://omc-nbi.carrier.local/oauth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&client_id=${OMC_CLIENT_ID}&client_secret=${OMC_CLIENT_SECRET}&scope=nbi.cell.read"
# => {"access_token":"eyJhbGci...","token_type":"Bearer","expires_in":3600}
```

第二步，按时间戳增量拉取小区工参（带游标翻页）：

```
GET https://omc-nbi.carrier.local/nbi/v1/cells?lastModifiedSince=2026-05-24T01:00:00Z&pageSize=500&cursor=
Authorization: Bearer eyJhbGci...
Accept: application/json
```

成功响应：

```
200 OK
Content-Type: application/json

{
  "nextCursor": "eyJvZmZzZXQiOjUwMH0=",
  "hasMore": true,
  "items": [
    {
      "gnbId": 450231, "nrCellId": 12, "rat": "NR",
      "longitude": 116.41280, "latitude": 39.90510,
      "azimuth": 120, "eTilt": 6, "mTilt": 2,
      "nrArfcn": 504990, "pci": 304, "maxTxPower": 538,
      "status": "ACTIVE", "modifiedTime": "2026-05-24T01:12:33Z"
    },
    {
      "enbId": 88012, "cellLcr": 3, "rat": "LTE",
      "longitude": 116.39950, "latitude": 39.91020,
      "azimuth": 240, "eTilt": 4, "mTilt": 3,
      "earfcn": 1850, "pci": 88, "maxTxPower": 462,
      "status": "DELETED", "modifiedTime": "2026-05-24T01:20:01Z"
    }
  ]
}
```

入库要点：`maxTxPower: 538` 经 /10 得 53.8 dBm；第二条 `status: DELETED` 做软删除；用 `nextCursor` 翻下一页直到 `hasMore=false`，并记录最大 `modifiedTime` 作为下次 `lastModifiedSince`。

## 失败 / 限流

令牌过期：

```
401 Unauthorized
{ "error": "TOKEN_EXPIRED", "message": "access token expired" }
```

业务接口限流：

```
429 Too Many Requests
Retry-After: 3
{ "error": "RATE_LIMITED", "message": "30 qps exceeded", "request_id": "omc_20260524_7712" }
```

游标失效（割接后数据基线变更）：

```
410 Gone
{ "error": "CURSOR_EXPIRED", "message": "cursor invalid, restart sync" }
```

处理：

- `401 TOKEN_EXPIRED`：自动调令牌接口刷新 `access_token` 后对本次请求重试一次；刷新逻辑集中在同步层拦截器，避免散落。
- `429`：按 `Retry-After` 退避重试，最多 3 次；将 `pageSize` 调小、降低翻页并发，避免冲击现网网管。
- `410 CURSOR_EXPIRED`：丢弃当前游标，回退为按 `lastModifiedSince` 重新拉取本批，必要时触发一次全量校准对账。
- 凡 `status=DELETED`：执行软删除并记审计，不可漏处理，否则规划库残留幽灵小区。
