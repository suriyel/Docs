---
title: 覆盖规划 概述
scenario: coverage-planning
tags: [domain, coverage-planning]
status: stable
owners: ['@ran-planning']
updated: 2026-05-24
---

# 覆盖规划 概述

## 领域概念

- 覆盖预测(Coverage Prediction)：基于传播模型在栅格上逐点计算下行接收电平与质量，输出 RSRP/SINR 等栅格图，是评估"信号能不能到、好不好"的核心手段。
- 栅格(Bin/Pixel)：预测的最小空间单元，城区典型 5m，郊区 10~25m。每个栅格记录服务小区、RSRP、SINR 等属性。
- 传播模型(Propagation Model)：路损计算公式，常用 SPM/Cost231-Hata(宏蜂窝)、UMa/UMi(3GPP 38.901，5G)、射线追踪(密集城区高精度)，需用路测/MR 数据做模型校正(Tuning)。
- 链路预算(Link Budget)：从发射功率到接收灵敏度逐项扣减增益/损耗，推算最大允许路损(MAPL)与覆盖半径。
- 覆盖门限：判定"有效覆盖"的电平/质量阈值，本平台默认 RSRP ≥ -110 dBm 且 SINR ≥ -3 dB 视为边缘可用，城区数据业务取 RSRP ≥ -105 dBm。
- 最佳服务小区(Best Server)：每栅格 RSRP 最强的小区，决定该栅格归属与切换关系。

## 主链路

确定规划区与栅格分辨率 → 加载站点工参与 DEM/DSM/clutter(地物)数据 → 选择并校正传播模型 → 逐栅格计算各小区 RSRP → 取 Best Server 并叠加干扰算 SINR → 生成 RSRP/SINR/重叠/弱覆盖图件 → 识别弱覆盖与过度重叠区域 → 针对问题区给出补站/调工参/室分建议 → 反馈到站点规划与频率规划迭代。

关键分支：弱覆盖区触发补盲(新增站或调下倾上抬)；重叠超标区触发收下倾/降功率；室内深度覆盖不足触发室分(DAS/数字室分)或室外打室内方案。

## 本场景文档
- coverage-metrics.md   RSRP/RSRQ/SINR 指标定义
- prediction-workflow.md   覆盖预测流程
- weak-overlap-coverage.md   弱覆盖与重叠覆盖识别
- indoor-outdoor.md   室内外覆盖策略
