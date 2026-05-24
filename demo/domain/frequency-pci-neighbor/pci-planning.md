---
title: 'PCI 规划:冲突/混淆/MOD3'
scenario: frequency-pci-neighbor
tags: [domain, frequency-pci-neighbor]
status: stable
updated: 2026-05-24
---

# PCI 规划:冲突/混淆/MOD3

## 概念与规则

PCI(Physical Cell Identity) 是 UE 在物理层区分小区的身份。LTE 共 504 个(0~503),5G NR 共 1008 个(0~1007)。PCI 由两部分组成:PCI = 3 × PCI组号(SSS,0~167) + 组内号(PSS,0~2)。因此 PCI mod 3 决定 PSS,也决定下行参考信号在频域的位置偏移。

PCI 规划要同时规避三类问题,这是本场景的核心约束:

- 冲突(Collision):两个互为邻区(或同覆盖)的小区分配了相同 PCI。UE 无法区分,导致同步、切换失败。硬约束:任意小区与其邻区 PCI 必须不同。
- 混淆(Confusion):同一个小区的两个不同邻区使用了相同 PCI。当 UE 上报该 PCI 触发切换时,源小区无法判断目标是哪个,切换失败。硬约束:任一小区的邻区列表内 PCI 不重复(即"一跳邻区无同 PCI",通常要求两跳无重复)。
- MOD3 干扰:相邻同频小区若 PCI mod 3 相同,其小区参考信号(CRS,LTE)或解调参考信号在相同频域位置,产生导频/参考信号同频干扰,严重恶化边缘 SINR 与解调性能。规划要求强相邻(重叠覆盖)的同频小区 PCI mod 3 错开。类似地 MOD30/MOD6 影响特定参考信号与 PUCCH,密集区也需错开。

复用距离:相同 PCI 须满足足够的地理复用距离(典型要求相同 PCI 间隔 ≥ 4~6 圈站点,远大于其覆盖半径),保证不在同一 UE 可见范围内。

## 状态与流转

PCI 规划状态:unassigned →(图着色/距离约束分配)assigned →(干扰与冲突/混淆校验)verified。新增站、调方位角/下倾改变邻区关系、增频改变同频集合,都会触发受影响小区集合的局部重分配。验证不过(检出 collision/confusion/MOD3 热点)回到 assigned 重排。

规划算法常建模为带约束图着色:小区为节点,强邻区关系为边,要求相邻节点 PCI 不同、邻区集合内不混淆、强同频边 MOD3 不同,在满足约束下最大化最小复用距离。

## 边界与特例

- 三类约束有优先级:冲突/混淆是硬约束(必须 0),MOD3 是软约束(尽量错开,密集重叠区强制)。频谱/规模受限时可放宽弱重叠处的 MOD3,但绝不能放宽冲突/混淆。
- 同站三扇区天然强相邻,其 PCI 必须 MOD3 两两不同(取同组连续 3 个 PCI 即可,如 3k/3k+1/3k+2),且不与紧邻站 MOD3 撞车。
- 5G PCI 空间(1008)大于 LTE(504),复用更宽松,但 Massive MIMO 波束重叠范围广,MOD3 影响区域更大,需更谨慎。
- 室分小区与室外宏站 PCI 要协调,避免室内外切换时冲突/混淆。
- 仅地理临近不足以判定"强相邻",应以覆盖预测的重叠关系(实际可见)为准生成约束边。

## 相关
- 强相邻关系/邻区列表来源见 ./neighbor-planning.md
- 同频集合来源见 ./frequency-reuse.md
- MOD3 干扰对 SINR/重叠覆盖的影响见 ../coverage-planning/weak-overlap-coverage.md、../coverage-planning/coverage-metrics.md
- 方位角/下倾调整改变邻区与 MOD3 分布见 ../site-planning/antenna-config.md
