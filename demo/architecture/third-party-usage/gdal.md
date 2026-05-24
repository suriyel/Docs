---
title: GDAL 封装与使用约束
tags: [architecture, third-party, gdal]
status: stable
owners: ['@platform-arch']
updated: 2026-05-24
related:
  - ../../decisions/0004-coverage-raster-storage.md
  - ../../decisions/0003-coordinate-system-standard.md
---

# GDAL 封装与使用约束

> 一句话：GDAL/OGR 是平台所有栅格（DEM、地物、覆盖结果）与地理矢量的统一读写与重投影引擎，必须经 `raster-io` 封装库调用，禁止业务代码散落 `gdal.Open` 与硬编码投影参数。

## 用途与选型

- 解决什么问题：读写 DEM 高程栅格、地物/建筑物高度栅格、覆盖预测结果栅格（GeoTIFF/COG），完成重投影（WGS84 经纬度 ↔ UTM 米制）、重采样、按工程范围裁剪、栅格代数与格式转换；OGR 负责 Shapefile/GeoJSON/GPKG 与 PostGIS 之间的矢量搬运。
- 版本基线：GDAL 3.8.4（含 PROJ 9.3.x、GEOS 3.12），Python 绑定 `osgeo` 来自同一编译；C++ 计算内核静态链接同版本 GDAL。Linux 容器统一基于官方 `ghcr.io/osgeo/gdal:ubuntu-full-3.8.4` 镜像，避免发行版自带旧版。
- 选型理由 / 重大决策：覆盖栅格采用 COG（Cloud Optimized GeoTIFF）+ 对象存储方案，GDAL 的 `/vsis3/` 虚拟文件系统可直接范围读 COG 分块，是该存储方案的基础——详见 [0004-coverage-raster-storage.md](../../decisions/0004-coverage-raster-storage.md)；坐标系标准见 [0003-coordinate-system-standard.md](../../decisions/0003-coordinate-system-standard.md)。

## 封装边界

- 统一入口 / 包装层：`raster-io`（Python 包 `ranplan.rasterio_ext`，C++ 侧 `geo/RasterDataset`）。封装 COG 写参数、坐标系白名单、重采样策略与 `/vsis3/` 凭证注入。
- 所有写出 GeoTIFF 必须经 `write_cog()` 工厂方法，统一加 `TILED=YES, COMPRESS=DEFLATE, PREDICTOR=2, BLOCKXSIZE=512, BLOCKYSIZE=512` 与内置概视金字塔（overview）。
- 禁止直接调用原始 API 的场景：
  - 禁止业务代码直接 `gdal.Warp` 时手填 `dstSRS` 字符串——必须传枚举的工程坐标系对象，由封装层翻译为 EPSG。
  - 禁止裸 `gdal.Open` 读对象存储路径——必须经封装层注入 `AWS_*` / 超时 / 重试配置。

## 使用约束

- 重投影统一用最近邻（分类/掩膜栅格）或双线性（连续量如 DEM/路损），覆盖结果重采样禁止用立方卷积以免产生越界外推值。
- 所有栅格读写显式校验 `GetProjection()` 非空且在坐标系白名单内（EPSG:4326 / 工程对应 UTM 带）；缺失投影信息的栅格一律拒绝处理。
- 必须显式管理生命周期：Python 侧 `ds = None` 触发 flush，C++ 侧用 RAII 包装；禁止依赖 GC 释放数据集句柄。
- NoData 值必须显式设置并随栅格元数据写出；覆盖结果用 `-9999`（dBm 场景）作为 NoData，禁止用 0（0 dBm 是合法强信号值）。
- 大栅格按 block 流式读写，单次 `ReadAsArray` 不得整幅加载超过 2GB；分块尺寸与 COG block 对齐。

## 已知坑

- GDAL 默认块缓存 `GDAL_CACHEMAX` 仅 5%（约几百 MB），多进程 Spark executor 下会爆内存或频繁换页——容器内必须显式按 executor 内存设为固定 MB 值（如 512），而非默认百分比。
- 经纬度（度）单位栅格直接做 `gdal.Warp` 缩放或缓冲会把「度」当米算，得到错误像元尺寸；任何按米的几何运算前必须先重投影到 UTM。
- COG 的 overview 必须在写主数据后生成且与压缩参数一致，否则 `/vsis3/` 范围读时金字塔层缺失会退化为整幅下载，拖慢前端瓦片预览。
- `osgeo.gdal` 默认不抛异常、出错返回 None，静默吞错——封装层必须 `gdal.UseExceptions()`。
- 同一 PROJ 网格文件版本必须与 PostGIS 一致，否则 DEM 与库内站点坐标重投影后对不齐（见 postgis.md 同类坑）。
- 多线程共享单个 `Dataset` 句柄非线程安全，并行计算须每线程各自 `Open`，或用块级只读复制。
