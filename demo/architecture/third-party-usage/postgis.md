---
title: PostGIS 封装与使用约束
tags: [architecture, third-party, postgis]
status: stable
owners: ['@platform-arch']
updated: 2026-05-24
related:
  - ../../decisions/0006-engineering-data-store.md
---

# PostGIS 封装与使用约束

> 一句话：PostGIS 是工程矢量数据（站点、小区、扇区、规划区域、路测轨迹）的唯一权威存储，所有空间读写必须经 `geo-data-service` 的封装层，禁止业务方拼裸 SQL 直连。

## 用途与选型

- 解决什么问题：存储与查询无线工程的矢量数据——基站站点（Point）、小区/扇区覆盖瓣（Polygon）、规划网格（Polygon）、路测/MDT 轨迹（LineString），并支持空间索引、空间关系查询（包含/相交/最近邻）与按行政区/工程范围裁剪。
- 版本基线：PostgreSQL 15.6 + PostGIS 3.4.2（含 `postgis_raster` 扩展，但栅格主存仍走 GDAL/对象存储，库内 raster 仅用于小幅 DEM 切片）。生产固定该组合，升级须先在预发跑全量空间查询回归。
- 选型理由 / 重大决策：相比 MySQL 空间扩展与自研 R-Tree 服务，PostGIS 的 GiST/SP-GiST 索引、`ST_*` 函数族、坐标系转换（`ST_Transform`）和与 GDAL 共用 PROJ 库的一致性是决定性优势——详见 [0006-engineering-data-store.md](../../decisions/0006-engineering-data-store.md)。

## 封装边界

- 统一入口 / 包装层：Java 侧 `geo-data-service` 模块的 `SpatialRepository`（基于 Spring Data JPA + Hibernate Spatial 6.x，几何类型用 JTS `Geometry`）；Python 侧仅算法批处理可用 `psycopg2 + shapely`，但只能连只读副本。
- 所有建表/加索引/坐标系定义统一走 Flyway 迁移脚本（`db/migration/`），禁止在运行期 `CREATE INDEX`。
- 禁止直接调用原始 API 的场景：
  - 禁止业务微服务自行 `new PGConnection()` 或在 Controller 层拼 `ST_*` 字符串 SQL——绕过参数化会导致 SQL 注入与坐标系混用。
  - 禁止在事务里跑大范围 `ST_Union`/`ST_Buffer` 全表聚合——应走离线 Spark 任务回写。

## 使用约束

- 所有几何列必须显式声明 SRID=4326（WGS84）入库；投影计算前在服务层 `ST_Transform` 到目标 UTM 带，禁止库内混存多 SRID。遵循 [coordinate-system.md](../constraints/coordinate-system.md)。
- 每张空间表必须对几何列建 GiST 索引，且查询必须命中 `&&`（bbox）预过滤后再算精确关系，禁止仅用 `ST_Contains` 不带 bbox。
- 单次空间查询返回几何要素不超过 5 万条；超出须分页或改走网格聚合，避免 JTS 反序列化 OOM。
- 写入统一用 `ST_GeomFromGeoJSON` 或参数化 WKB，禁止字符串拼接 WKT。
- 几何入库前必须 `ST_IsValid` 校验，无效几何用 `ST_MakeValid` 修复或拒绝；自相交多边形不得入库。
- 连接池（HikariCP）单服务上限 20，长事务超时 30s；只读分析查询走只读副本数据源 `ro-datasource`。

## 已知坑

- `ST_Transform` 依赖 PROJ 的基准面网格文件，PostGIS 与 GDAL 若 PROJ 版本不一致，同一坐标转换结果会有亚米级偏差——必须锁定两者共用 PROJ 9.3.x。
- GiST 索引在 `ST_DWithin` 中只有「距离用米」时才需先转投影坐标系；直接对 4326 经纬度用度数当米会算错邻近，路测匹配站点时尤其致命。
- 大批量 `INSERT` 几何不走 `COPY` 时极慢；站点批导（10 万+）必须用 `COPY ... FROM STDIN`（二进制 WKB），实测比逐条 INSERT 快 40 倍以上。
- `postgis_raster` 的 `ST_Value` 逐像元取值在覆盖栅格上慢且占连接，DEM/覆盖结果取点一律走 GDAL 服务而非库内 raster。
- 自动 `VACUUM` 跟不上路测轨迹高频写入，几何表膨胀导致 GiST 索引退化——对 `drive_test_track` 等高写表配置激进 autovacuum（`autovacuum_vacuum_scale_factor = 0.05`）并周期 `REINDEX`。
- 分区表（按工程 ID HASH 分区）上的跨分区空间 JOIN 不会自动用每分区局部索引并行，需显式 `SET enable_partitionwise_join = on`。
