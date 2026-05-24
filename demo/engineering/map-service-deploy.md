---
title: 地图瓦片服务部署与缓存
tags: [engineering, deploy]
status: stable
updated: 2026-05-24
---

# 地图瓦片服务部署与缓存

前端地图叠加底图、行政边界矢量瓦片，以及覆盖预测结果栅格瓦片（按 RSRP 着色）。瓦片量大、访问热点集中（用户反复缩放同一规划区），需要合理的服务部署与多级缓存。本文记录瓦片服务的部署结构、生成与缓存策略。

## 背景 / 现象

瓦片来源有三类：(1) 底图，外部矢量瓦片服务代理；(2) 行政/路网矢量瓦片，PostGIS + MVT 实时生成；(3) 覆盖结果栅格瓦片（PNG），由覆盖计算结果切片。早期所有瓦片直连 PostGIS 实时渲染，高缩放级别下 QPS 一上来 DB CPU 打满、首屏 P95 超 3 秒。

## 做法 / 排查步骤

1. 分层部署结构。CDN/Nginx（边缘缓存）→ tile-service（Spring，无状态、多副本）→ Redis（热瓦片）→ PostGIS（矢量源）/ 对象存储（预切栅格）。tile-service 用 K8s Deployment，`replicas: 3`，前置 Ingress：
   ```bash
   helm upgrade --install tile-service deploy/charts/tile-service \
     -f values-prod.yaml --set image.tag=${GIT_SHA} --namespace ran-prod --atomic
   ```

2. 矢量瓦片实时生成 + 缓存。行政/路网用 PostGIS `ST_AsMVT` 生成 MVT，按 `z/x/y` 请求：
   ```sql
   SELECT ST_AsMVT(t, 'admin', 4096, 'geom') FROM (
     SELECT id, name, ST_AsMVTGeom(geom, ST_TileEnvelope(:z,:x,:y), 4096, 64, true) AS geom
     FROM admin_boundary
     WHERE geom && ST_TileEnvelope(:z,:x,:y)
   ) t;
   ```
   `admin_boundary.geom` 建 GiST 空间索引（`CREATE INDEX ... USING GIST (geom)`），并对高缩放级别预简化（`ST_Simplify` 分级表），否则低 zoom 下顶点过多。生成结果按 `z/x/y` 为 key 写 Redis，TTL 按数据更新频率设（行政边界基本不变，TTL 7 天）。

3. 覆盖结果栅格瓦片预切。覆盖计算产出的 GeoTIFF 用 `gdal2tiles.py` 预切成 XYZ PNG 金字塔，离线推到对象存储：
   ```bash
   gdal2tiles.py --zoom=8-16 --processes=8 --xyz --webviewer=none \
     coverage_BS_project42.tif /tiles/project42/
   ```
   tile-service 只做反代 + 鉴权，不做实时渲染。规划结果一旦定版即不变，适合预切。

4. 多级缓存与失效。
   - 边缘：Nginx `proxy_cache`，对栅格瓦片 `Cache-Control: public, max-age=86400`；矢量瓦片 `max-age=3600`。
   - Redis：热瓦片 LRU，`maxmemory-policy allkeys-lru`，容量按热点区评估（约 8GB）。
   - 失效：覆盖结果重算后，按 `project{id}` 前缀清理 —— `SCAN` + `UNLINK`（不要用 `KEYS`，会阻塞）；对象存储侧 retag 版本目录 `/tiles/project42/v3/`，前端拼版本号绕过 CDN 旧缓存，避免「重算了但看到旧覆盖图」。

5. 性能验证。用 `wrk -t8 -c200 -d30s 'http://tile-service/tiles/project42/14/13456/6789.png'` 压测；关注 Redis 命中率（`INFO stats` 的 `keyspace_hits/misses`，目标 >90%）与 PostGIS 是否仍有突发慢查询（`pg_stat_statements`）。优化后矢量瓦片 P95 从 3s 降到 180ms，DB CPU 峰值从 95% 降到 30%。

## 注意事项
- 失效务必用 `SCAN`/`UNLINK`，禁用 `KEYS *`，生产上 `KEYS` 会阻塞整个 Redis 实例。
- 栅格瓦片版本化目录 + 前端拼版本号，是避免 CDN/浏览器旧缓存导致「覆盖图不更新」投诉的关键；不要原地覆盖同名瓦片。
- `ST_AsMVTGeom` 的 extent（4096）与 buffer（64）要和前端一致，否则瓦片边界出现接缝或要素被裁断。
- 预切瓦片占存储大，按 zoom 8-16 而非全级别，超过 16 级用矢量或按需实时渲染，避免金字塔爆炸式增长。
