---
title: 频率分配与 PCI 复用
scenario: resource-assignment
tags: [algorithm, resource-assignment]
status: stable
updated: 2026-05-24
---

# 频率分配与 PCI 复用

频率分配（含 PCI/标识复用规划）在有限频点/PCI 资源下，为各小区指派载频或复用同一标识，使复用同一资源的小区间隔足够远、互不干扰。它把覆盖预测的干扰矩阵转成「复用约束图」，在满足复用距离的前提下最小化资源数或最大化频谱复用度。

## 输入 / 输出

- 输入：
  - 小区集合 cells[]、可用频点池 freqs[]（或可复用的 PCI/PRACH/根序列池）
  - 干扰矩阵 IM[i][j]（来自 sinr-interference.md，量化 i 对 j 的同频干扰强度）
  - 最小复用距离 d_reuse 或最大可容忍干扰门限 I_max
  - 站型权重（高功率宏站需更大复用距离）
- 输出：每小区频点/复用资源 id；复用方案质量（最差 SINR、复用因子、残留干扰对）

## 思路

把「干扰超门限的小区对」连边构成复用约束图：连边的两点不能同频。这又是图着色（颜色=频点），但边权来自连续干扰强度而非纯几何相邻。

```
function assign_frequency(cells, freqs, IM, I_max):
    # 1. 建复用约束图：干扰超门限即连边
    G = empty_graph()
    for (i, j) in pairs(cells):
        if IM[i][j] > I_max or dist(i,j) < d_reuse(i,j):
            add_edge(G, i, j, weight=IM[i][j])
    # 2. 着色：颜色 = 频点，相邻不同色
    order = sort_by_weighted_degree_desc(G)
    freq = {}
    for v in order:
        used = { freq[u] for u in neighbors(G,v) if u in freq }
        cand = [f for f in freqs if f not in used]
        if cand:
            freq[v] = pick_max_reuse_distance(cand, v, freq)  # 同频者尽量远
        else:
            freq[v] = min_interference_color(v, freq, IM)     # 频点不足，择干扰最小
    return freq
```

若可用频点数 ≥ 图色数则零干扰复用；频点不足（频谱受限）时退化为「同频组网 + 复用距离最大化」：把同频小区尽量拉远，等价于在固定颜色数下最小化加权同色边和。固定复用因子 N=3/7 是该图在规则六边形栅格上的特解。

## 复杂度

- 时间：建图遍历小区对 O(M²)（用干扰矩阵稀疏性降到 O(E)，E 为有干扰的对数）；加权着色 O(E + V·log V)；整体 O(E + V·log V)。
- 空间：约束图邻接表 O(V + E)，频点表 O(V)。

## 边界与取舍

- 频点充足 vs 受限：充足时纯着色求零干扰；受限（同频组网）时目标转为最小化加权同色边，是带权优化而非可满足问题。
- 门限 I_max 取舍：门限松则边少、复用密但干扰风险高；紧则边多、需更多频点。应与 SINR 目标联动设定。
- 与 PCI 联动：PCI 复用同理（同 PCI 须拉开足够距离避免 PCI 碰撞），可与频率分配共用复用约束图框架；但 PCI 还叠 MOD3，见 pci-assignment.md。
- 站型差异：高功率宏站覆盖大，复用距离需按 EIRP/覆盖半径自适应，不能全网一刀切 d_reuse。
- 边界与外部干扰：规划区外的同频站需纳入约束（作为锁定顶点），否则边界小区被低估干扰。
- 稳定性：增量加站时局部重分配，避免全网换频引发大面积参数变更与现网割接风险。
