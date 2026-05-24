---
title: PCI 分配（图着色）
scenario: resource-assignment
tags: [algorithm, resource-assignment]
status: stable
updated: 2026-05-24
---

# PCI 分配（图着色）

PCI（Physical Cell Identity，物理小区标识）分配把 3GPP 定义的 504 个 PCI（LTE：3×168，由 PSS 0–2 与 SSS 0–167 组合）指派给各小区，使相邻小区不冲突、不混淆且 MOD3 错开。本质是带额外约束的图着色问题：小区为顶点，冲突关系为边，PCI 为颜色。

## 输入 / 输出

- 输入：
  - 小区集合 cells[]
  - 冲突图 G_conflict：服务区直接相邻或强重叠的小区对（来自 best-server.md / sinr-interference.md）
  - 混淆图 G_confuse：同一小区的两个邻区之间（二跳邻居）
  - 可用 PCI 池（默认 0–503）、已锁定 PCI（边界站、跨规划区协调）
- 输出：每小区 PCI ∈ [0,503]，满足冲突/混淆/MOD3 约束；冲突报告（无法满足处的残留冲突列表与降级建议）

## 思路

约束有三层：(1) 冲突——相邻小区 PCI 不同；(2) 混淆——一小区的两邻区 PCI 不同（否则切换/测量歧义）；(3) MOD3——相邻小区 PCI mod 3 不同，使主同步信号 PSS 错开、参考信号频域位置（v-shift = PCI mod 3 / mod 6）不碰撞，减小 RS 干扰。用贪心 + 约束传播 + 冲突回溯求解。

```
function assign_pci(cells, G_conflict, G_confuse, pool):
    order = sort_by_degree_desc(cells)        # 度数大的先着色（DSATUR 思想）
    pci = {}
    for v in order:
        forbidden = set()
        for u in neighbors(G_conflict, v):
            if u in pci:
                forbidden.add(pci[u])              # 冲突约束
                forbidden |= same_mod3(pci[u])     # MOD3 约束：禁同 mod3 值
        for u in neighbors(G_confuse, v):
            if u in pci: forbidden.add(pci[u])      # 混淆约束
        cand = [p for p in pool if p not in forbidden]
        if cand:
            pci[v] = pick_best(cand, v)             # 复用距离最大者优先
        else:
            pci[v] = relax_and_record(v)            # 无可行色：择最小冲突代价
    local_search(pci, G_conflict, G_confuse)        # 禁忌搜索消残留冲突
    return pci
```

MOD3 约束等价于：把 504 色按 mod3 分成 3 组，相邻顶点必须取不同组，相当于先对图做一次 3-着色再在组内选具体 PCI——这正是 MOD3 比纯冲突约束更难满足的原因（高度相邻区可能无 3 色解，需回溯/放松）。

## 复杂度

- 时间：顶点 V、边 E。DSATUR 贪心 O(V·log V + E)（度排序 + 邻居扫描）；后续禁忌搜索每轮 O(E)，迭代 T 轮为 O(T·E)。整体近似 O(E + T·E)。
- 空间：邻接表 O(V + E)，PCI 表与禁忌表 O(V)。

## 边界与取舍

- NP 难本质：图着色无多项式精确解，全网用启发式；密集冲突区（如室分 + 宏站重叠）可能无满足 MOD3 的解，按优先级保冲突、放 MOD3。
- MOD3 vs MOD30：LTE 还关注 MOD6（CRS v-shift）/MOD30（上行 DMRS）；5G 关注 MOD4/MOD30。约束越多可行解越少，按制式开关相应约束。
- 顺序敏感：贪心着色结果依赖顶点顺序，DSATUR（按饱和度选下一个）通常优于随机；不同种子可多跑取最优。
- 边界协调：与邻规划区交界的小区 PCI 须锁定为协调值，作为图着色的预着色约束，否则跨区冲突。
- 残留冲突处理：无解时输出最小冲突集与建议（调下倾减重叠、加站分裂），而非强行同色；冲突应可视化定位到具体小区对。
- 增量调整：新增/搬迁单站时只在其二跳邻域局部重着色，避免全网扰动，保持已有 PCI 稳定。
