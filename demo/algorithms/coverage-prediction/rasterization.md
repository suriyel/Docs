---
title: 栅格化预测流程
scenario: coverage-prediction
tags: [algorithm, coverage-prediction]
status: stable
updated: 2026-05-24
---

# 栅格化预测流程

栅格化预测流程是覆盖预测的编排骨架：把规划区切成统一分辨率的栅格，按瓦片分块，对每个栅格预筛出少量候选小区，再调用 RSRP/SINR 计算，最终拼接成专题栅格图。它的核心价值是把朴素的 O(W·H·M) 全连接计算压到 O(W·H·K)。

## 输入 / 输出

- 输入：
  - 规划区包围盒 bbox（经纬度），分辨率 res（m，典型 5/10），由此确定栅格宽高 W×H
  - DEM/DSM 高程瓦片（用于有效挂高与遮挡）
  - 小区列表 cells[]（位置、EIRP、频段、方向图、覆盖半径上限 R_max）
  - 传播模型选择策略（按区域路由经验模型/射线追踪）
- 输出：
  - 栅格坐标系定义（原点、res、行列数、投影）
  - 每栅格的候选小区集合 candidates[g]（供下游复用）
  - RSRP/SINR/best-server 三类对齐栅格矩阵（拼接后的整图或瓦片集）

## 思路

按瓦片遍历，每瓦片先建小区空间索引，预筛掉距离过远/方位背向的小区，再逐栅格求值，最后写回瓦片缓冲。

```
function rasterize(bbox, res, cells, model):
    W, H = ceil(bbox.width/res), ceil(bbox.height/res)
    grid = define_grid(bbox, res)               # 行列 → 经纬度映射
    cell_index = build_grid_index(cells)        # 按覆盖半径建网格哈希
    for tile in split_tiles(grid, TILE=256):    # 瓦片分块，利于并行/缓存
        for g in tile.cells:                     # 每个栅格中心点
            lonlat = grid.to_lonlat(g)
            cand = []
            for c in cell_index.query(lonlat, R_max):   # 预筛：距离 ≤ R_max
                if within_main_lobe_or_close(c, lonlat): # 方位/距离粗剪
                    cand.append(c)
            cand = topN_by_distance(cand, K)     # 限制候选上限 K
            candidates[g] = cand
            rsrp[g]  = compute_rsrp(g, cand, model, dem)   # 见 rsrp-computation
        flush_tile(tile)                          # 写回并释放，控制内存
    sinr        = compute_sinr(rsrp, candidates)  # 见 sinr-interference
    best_server = pick_best_server(rsrp)          # 见 best-server
    return rsrp, sinr, best_server
```

预筛是性能关键：覆盖半径网格哈希把全网 M 小区降到每栅格 O(K) 候选；瓦片化让热数据驻留 L2/L3 缓存并天然支持多线程/分布式分片。

## 复杂度

- 时间：栅格数 W·H，每栅格候选 K，单候选求值常数级 → O(W·H·K)；预筛索引构建 O(M)。射线追踪区域单点更重，见 ray-tracing.md。
- 空间：单瓦片缓冲 O(TILE²·K) 常驻，整图输出 O(W·H)（可落盘瓦片，常驻 O(TILE²)）。

## 边界与取舍

- 分辨率取舍：res 越小越精细但 W·H 平方增长；城区 5m、郊区 10m、广域 20m 分级，按区域混合分辨率。
- 候选上限 K：K 太小漏掉远处强干扰源使 SINR 偏乐观，太大拖慢且收益递减；按场景设 8～20 并按电平阈值二次裁剪。
- 边界瓦片：栅格落在 bbox 边缘时候选小区可能在区外，预筛需向外扩 R_max 的缓冲带，否则边缘覆盖被低估。
- 重算粒度：单站参数变更只需重算其覆盖半径覆盖的瓦片，配合 git 增量与瓦片缓存避免全图重跑。
- 坐标与投影：经纬度需投影到等距平面算距离，跨 UTM 带规划区要统一投影，否则距离误差累积。
