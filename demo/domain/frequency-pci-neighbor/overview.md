---
title: 频率/PCI/邻区规划 概述
scenario: frequency-pci-neighbor
tags: [domain, frequency-pci-neighbor]
status: stable
owners: ['@ran-planning']
updated: 2026-05-24
---

# 频率/PCI/邻区规划 概述

## 领域概念

- 频点/频段:LTE 用 EARFCN 表征下行/上行频点,5G NR 用 NR-ARFCN + 频段号(如 n78=3.5GHz)。带宽决定 PRB 数与容量。
- 频率复用(Frequency Reuse):同一频率在不同小区重复使用以提升频谱利用,复用越紧(复用因子越小)容量越高但同频干扰越强。
- PCI(Physical Cell Identity,物理小区标识):LTE 共 504 个(0~503),NR 共 1008 个(0~1007),由主辅同步信号承载,是 UE 区分小区的物理身份。
- MOD3/MOD30:PCI 对 3 取模决定主同步信号(PSS)组与下行参考信号频域位置,MOD3 相同的邻近小区会产生导频/参考信号干扰。
- 邻区(Neighbor):为切换/重选配置的相邻小区关系,分同频/异频/异系统,组织为邻区列表(NCL)。
- PRACH 根序列(Root Sequence):随机接入前导(Preamble)由 ZC 序列生成,根序列规划避免相邻小区前导碰撞。

## 主链路

确定可用频段/带宽与频率复用方案 → 为每小区分配频点 → 规划 PCI(满足复用距离、避开 MOD3/混淆/冲突)→ 基于地理与覆盖关系生成邻区列表 → 规划 PRACH 根序列(避免接入冲突)→ 输出到工参表 → 经覆盖/干扰预测复核(同频/MOD3 干扰是否达标)迭代。

关键分支:PCI/频率/邻区互相耦合,某项冲突常需联动调整;干扰复核不达标回退重新分配;新增站点/扩容增频触发局部重规划。

## 本场景文档
- frequency-reuse.md   频率复用与规划
- pci-planning.md   PCI 规划:冲突/混淆/MOD3
- neighbor-planning.md   邻区规划
- prach-planning.md   PRACH 根序列规划
