---
title: DEM 地形高程数据服务调用示例
tags: [api, external, dem-terrain]
status: stable
updated: 2026-05-24
---

# DEM 地形高程数据服务调用示例

本页给出点高程查询与区域切片批量下载两条主线的正常调用与失败处理示例，含真实 URL、请求头、JSON 与 curl。

## 正常调用：批量点高程查询（用于传播剖面）

沿发射站点到接收点的剖面采样若干坐标，一次性查询高程：

```
POST https://api.terradem.example.com/v2/elevation
Authorization: Bearer ${TERRADEM_TOKEN}
Content-Type: application/json

{
  "resolution": "12.5m",
  "points": [
    {"lat": 39.9042, "lon": 116.4074},
    {"lat": 39.9081, "lon": 116.4150},
    {"lat": 39.9120, "lon": 116.4226}
  ]
}
```

成功响应（高程单位米，基准 EGM2008）：

```
200 OK
Content-Type: application/json

{
  "resolution": "12.5m",
  "datum": "EGM2008",
  "results": [
    {"lat": 39.9042, "lon": 116.4074, "elevation": 43.6},
    {"lat": 39.9081, "lon": 116.4150, "elevation": 45.1},
    {"lat": 39.9120, "lon": 116.4226, "elevation": -32768}
  ]
}
```

第三个点 `-32768` 为 NoData 空洞，传播侧用前后邻点线性插值填补后再算剖面。

## 正常调用：区域 DEM 切片异步下载

```bash
# 1) 提交下载任务（30m，覆盖一个规划栅格区）
curl -s -X POST "https://api.terradem.example.com/v2/tiles/download" \
  -H "Authorization: Bearer ${TERRADEM_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"resolution":"30m","format":"geotiff","bbox":[116.20,39.80,116.60,40.05]}'
# => {"task_id":"dl_7f3a","status":"queued"}

# 2) 轮询任务状态（间隔 >= 5s）
curl -s "https://api.terradem.example.com/v2/tiles/download/dl_7f3a" \
  -H "Authorization: Bearer ${TERRADEM_TOKEN}"
# => {"task_id":"dl_7f3a","status":"succeeded","download_url":"https://dl.terradem.example.com/pkg/dl_7f3a.tif?exp=1716537600","expires_in":3600}
```

下载链接 1 小时内有效，取包后存入我方对象存储按区域缓存。

## 失败 / 限流

```
# 批量点数超限
400 Bad Request
{ "error": "TOO_MANY_POINTS", "message": "max 1000 points per request", "request_id": "td_20260524_021" }

# 区域面积超限（12.5m 档 > 2500 km²）
400 Bad Request
{ "error": "AREA_TOO_LARGE", "message": "12.5m bbox max 2500 km2", "request_id": "td_20260524_044" }

# 点查询限流
429 Too Many Requests
Retry-After: 1
{ "error": "RATE_LIMITED", "message": "50 qps exceeded" }
```

处理：

- `TOO_MANY_POINTS`：剖面采样点超 1000 时按距离分片成多请求，结果按序拼接。
- `AREA_TOO_LARGE`：将大 bbox 网格化切分为多个子任务并发下载（受单账号并发 3 限制），落地后拼接为本地缓存。
- `429`：按 `Retry-After` 退避，最多重试 3 次；传播任务侧将剖面查询合批，降低 QPS 压力。
- NoData（`-32768`）：不是错误码而是值，须在数据清洗阶段插值填补，禁止直接进传播模型。
