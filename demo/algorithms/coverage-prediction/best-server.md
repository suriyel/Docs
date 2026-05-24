---
title: 最佳服务小区判定
scenario: coverage-prediction
tags: [algorithm, coverage-prediction]
status: stable
updated: 2026-05-24
---

# 最佳服务小区判定

最佳服务小区（Best Server）判定为每个栅格选出主服务小区——通常是 RSRP 最强者，并叠加切换迟滞与最小电平门限，产出 best-server 标签图。该图划定了各小区的实际覆盖范围（服务区），是计算重叠覆盖、生成邻区与评估越区覆盖的基础。

## 输入 / 输出

- 输入：
  - 稀疏 RSRP 矩阵 RSRP[g][c]（dBm）
  - 最小服务门限 rsrp_min（如 −110 dBm，低于则判为无覆盖/弱覆盖）
  - 切换迟滞 hysteresis（dB，避免边界抖动，典型 2～3 dB）
  - 可选：小区优先级/频段优先（同电平下偏好的承载层）
- 输出：
  - best-server 标签图 BS[g] = 服务小区 id（或 NO_SERVICE）
  - 第二强小区图 SS[g]（用于重叠覆盖与邻区生成）
  - 服务区面积、各小区主覆盖栅格集（供 neighbor-generation.md / pci-assignment.md）

## 思路

对每栅格取 RSRP 最大者；若最强电平低于门限判无覆盖；用迟滞保证与上一轮/相邻栅格判定的稳定性。

```
function pick_best_server(rsrp, rsrp_min, hyst):
    for g in grid:
        ranked = sort_desc(rsrp[g] by value)     # 候选按电平降序
        if empty(ranked) or ranked[0].rsrp < rsrp_min:
            BS[g] = NO_SERVICE
            continue
        top = ranked[0]
        # 迟滞：仅当显著强于次强或沿用历史更稳定时切换
        second = ranked[1] if len(ranked) > 1 else None
        if second and (top.rsrp - second.rsrp) < hyst:
            # 临界区：按优先级/历史标签打破平局，减少锯齿边界
            top = tie_break(top, second, priority, prev_BS[g])
        BS[g] = top.cell
        SS[g] = second.cell if second else NONE
    return BS, SS
```

服务区由 BS 标签的连通区域定义；BS 与 SS 之差（top.rsrp − second.rsrp）反映边缘重叠程度，是越区覆盖与邻区强度的直接度量。

## 复杂度

- 时间：每栅格对 K 候选求最大/次大 O(K)（无需全排序，一次扫描取前二即可）；全图 O(W·H·K)。
- 空间：BS/SS 标签图各 O(W·H)；服务区聚合按小区桶存 O(W·H)。

## 边界与取舍

- 取最强 vs 取前二：实际只需 top 与 second，避免对 K 候选全排序，单次线性扫描更省。
- 迟滞作用：无迟滞时电平相近区域 BS 标签随阴影/数值抖动产生锯齿边界与碎片服务区；迟滞 + 平局打破让边界平滑，但过大迟滞会黏滞导致服务区不更新。
- 门限语义：rsrp_min 以下判 NO_SERVICE 用于识别覆盖空洞；弱覆盖（接近门限）也应单独着色供规划关注。
- 同电平多频段：双层网（如 LTE + NR）下最强未必最优，需按层优先级/分流策略而非纯电平，留 priority 钩子。
- 与下游联动：BS/SS 给出的重叠关系直接驱动 neighbor-generation.md（谁该互为邻区）与 pci-assignment.md（服务区相邻者不可同 PCI）。
- 碎片化处理：孤立小面积服务区可做形态学清理或最小服务区合并，避免规划噪声。
