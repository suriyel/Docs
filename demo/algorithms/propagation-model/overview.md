---
title: 传播模型 算法概述
scenario: propagation-model
tags: [algorithm, propagation-model]
status: stable
owners: ['@algo']
updated: 2026-05-24
---

# 传播模型 算法概述

无线传播模型把发射功率、频率、收发天线高度与地物地形换算为路径损耗（Path Loss, PL），是覆盖预测的基础内核：给定 EIRP 后，每个栅格的接收电平 = EIRP − PL − 馈线/穿透损耗 + 天线增益。本场景覆盖三类模型与一套校正流程：经验模型（Okumura-Hata、COST231-Hata）、确定性模型（射线追踪），以及用 CW 实测数据回归修正模型参数的模型校正。

## 问题

输入是收发两点的几何关系（基站经纬度与挂高、栅格中心经纬度）、链路频率、地物分类（dense urban / urban / suburban / rural / water）和 DEM/DSM 高程，输出是该链路在自由空间之上的附加路径损耗（dB）。规模约束：单基站覆盖半径内通常 1e5～1e6 个 5m/10m 栅格，全网数万站，需要在分钟级完成一轮重算，因此模型选型必须在精度与单点求值开销之间权衡。

## 方案选型

- 经验模型（Hata / COST231）vs 确定性模型（射线追踪）：经验模型单点 O(1)、参数少、对宏蜂窝平坦城区精度足够（RMSE 6～10 dB），适合全网批量预测；射线追踪逐射线求交，单点开销随场景几何复杂度上升，精度高（RMSE 3～6 dB）但慢几个数量级，仅用于密集城区/室分/微站等高价值区域。
- Okumura-Hata vs COST231-Hata：前者标定频段 150～1500 MHz，适用于 GSM900/部分 LTE 低频；后者把上限扩展到 2000 MHz，覆盖 1800/2100 MHz，5G n78（3.5 GHz）则需外推或改用射线追踪。
- 固定经验参数 vs 模型校正：直接用标准公式存在系统性偏差；用本地 CW 路测做最小二乘回归修正截距/斜率/地物修正项，可把 RMSE 再压低 2～4 dB，是工程交付的标准动作。

## 本场景文档
- okumura-hata.md   Okumura-Hata 路径损耗模型（150–1500 MHz 宏蜂窝经验模型）
- cost231-hata.md   COST231-Hata 模型（1500–2000 MHz 扩展，含城区修正）
- ray-tracing.md   射线追踪确定性模型（反射/绕射多径求和）
- model-calibration.md   模型校正（CW 路测 + 最小二乘拟合修正参数）
