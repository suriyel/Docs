---
title: 邻区自动生成
scenario: resource-assignment
tags: [algorithm, resource-assignment]
status: stable
updated: 2026-05-24
---

# 邻区自动生成

邻区自动生成基于站间距离与服务区覆盖重叠，为每个小区生成切换邻区列表（NCL）。好的邻区表既要覆盖所有可能的切换方向（漏配会导致掉话），又要控制数量（冗余邻区浪费测量资源、增加切换乒乓）。它消费覆盖预测的 best-server/second-server 重叠关系，输出对称、限长的邻区对。

## 输入 / 输出

- 输入：
  - 小区集合 cells[]（位置、方位角、覆盖半径）
  - 覆盖重叠数据：best-server BS[g] 与 second-server SS[g]（来自 best-server.md），统计每对小区的重叠栅格数与平均重叠电平
  - 距离上限 d_max、邻区数量上限 N_max、重叠占比门限 overlap_min
- 输出：每小区邻区列表 NCL[c]（按重叠强度/优先级排序）、邻区关系对称性报告、漏配/冗余告警

## 思路

候选来自两路：距离近的小区 + 服务区相邻（BS=i 与 SS=j 共现多）的小区；合并打分排序后取 Top-N，再做对称化。

```
function generate_neighbors(cells, BS, SS, d_max, N_max):
    # 1. 统计服务区重叠：BS=i 且 SS=j 的栅格计数
    overlap = count_pairs(BS, SS)              # overlap[i][j] = 重叠栅格数
    NCL = {}
    for i in cells:
        cand = {}
        # 距离路：半径内的小区
        for j in cells_within(i, d_max):
            cand[j] = w_dist * distance_score(i, j)
        # 重叠路：实际边界相邻者（更可信）
        for j, n in overlap[i].items():
            ratio = n / coverage_area(i)
            if ratio >= overlap_min:
                cand[j] += w_overlap * ratio    # 重叠占比加权
        ranked = sort_desc(cand by score)
        NCL[i] = take_top(ranked, N_max)
    symmetrize(NCL)                            # i→j 则补 j→i（切换需双向）
    flag_missing_and_redundant(NCL, overlap)
    return NCL
```

打分综合距离与重叠：纯距离会把被山体/建筑遮挡的近邻误加、漏掉沿街道越区覆盖的远邻；以 second-server 实际重叠为主权重更贴近真实切换发生处。对称化保证 i 把 j 当邻区时 j 也把 i 当邻区，否则单向切换失败。

## 复杂度

- 时间：重叠统计扫描全图 O(W·H)；每小区候选来自半径内 K 个邻站 O(M·K)；排序取 Top-N O(M·K·log K)。整体 O(W·H + M·K·log K)。
- 空间：重叠矩阵稀疏 O(E)（有重叠的对），NCL 表 O(M·N_max)。

## 边界与取舍

- 距离 vs 重叠：纯距离简单但易误判遮挡场景；重叠更准但依赖覆盖预测质量。生产用两者加权，重叠为主、距离兜底。
- N_max 取舍：邻区太少漏配致掉话，太多增测量负担与乒乓切换；LTE 典型每小区 16～32 个，按重叠强度截断。
- 对称性：切换本质双向，必须对称化；若一向超 N_max 被截断，需保证关键方向不被裁掉（按重叠强度而非字典序截断）。
- 漏配检测：对比实际重叠强但未入表的对，输出漏配告警；冗余检测剔除长期零切换的邻区，闭环优化。
- 同频/异频邻区：异频/异系统邻区（用于负载均衡/覆盖兜底）规则不同，需分类生成，本流程先处理同频切换邻区。
- 与覆盖预测耦合：邻区质量上限由 best-server.md 的重叠数据精度决定；预测不准则邻区表不可信，应在覆盖图校验后再生成。
