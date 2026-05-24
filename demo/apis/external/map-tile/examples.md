---
title: MapTile 地图瓦片服务调用示例
tags: [api, external, map-tile]
status: stable
updated: 2026-05-24
---

# MapTile 地图瓦片服务调用示例

本页给出经我方瓦片网关代理后的瓦片请求示例，覆盖正常拉取与失败/限流两类，含真实 URL、请求头与处理建议。

## 正常调用：请求一块矢量底图瓦片

请求北京城区某层级瓦片（`z=12, x=3417, y=1565`）：

```
GET https://gw.ranplan.local/maptile/vec/12/3417/1565.png
Host: gw.ranplan.local
Accept: image/png
Referer: https://ranplan.local/
If-None-Match: "w/maptile-vec-12-3417-1565"
```

curl 验证（直接打三方网关需带 Key，仅供后端联调）：

```bash
curl -s -o tile.png -w "%{http_code} %{size_download}B\n" \
  -H "X-Api-Key: ${MAPTILE_API_KEY}" \
  "https://api.maptile.example.com/vec/12/3417/1565.png?crs=3857"
```

成功响应（返回二进制 PNG，关键响应头如下）：

```
200 OK
Content-Type: image/png
Content-Length: 18342
Cache-Control: public, max-age=604800
ETag: "w/maptile-vec-12-3417-1565"
X-Tile-Cache: HIT
```

`X-Tile-Cache: HIT` 表示命中我方网关缓存、未回源三方、不计配额；`MISS` 则本次回源计费。`304 Not Modified` 表示前端 `If-None-Match` 命中，直接复用本地瓦片。

## 失败 / 限流

QPS 超限响应：

```
429 Too Many Requests
Retry-After: 2
Content-Type: application/json

{ "error": "RATE_LIMITED", "message": "qps exceeded, limit=200", "request_id": "mt_20260524_8841" }
```

日配额耗尽响应：

```
403 Forbidden
Content-Type: application/json

{ "error": "QUOTA_EXCEEDED", "message": "daily tile quota 5000000 reached", "reset_at": "2026-05-25T00:00:00+08:00" }
```

层级越界 / 无影像：

```
404 Not Found        # z>18 或瓦片坐标越界
204 No Content       # 该区域无影像数据（img 层常见）
```

处理：

- `429`：读取 `Retry-After` 退避，仅重试视口中心瓦片；前端节流并发瓦片请求数到 ≤ 6，避免拖动地图时瞬时请求风暴。
- `403 QUOTA_EXCEEDED`：网关切换为“纯缓存模式”，仅服务已缓存瓦片，未命中区域渲染灰底占位并上报告警，等次日 `reset_at` 恢复回源。
- `404`：前端强制 `maxZoom=18`，越界不发请求；若仍收到则渲染空白瓦片。
- `204`：渲染统一灰底占位图，记 `request_id` 便于与三方对账，不弹错误提示。
