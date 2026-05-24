---
title: 覆盖预测流程
scenario: coverage-planning
tags: [domain, coverage-planning]
status: stable
updated: 2026-05-24
---

# 覆盖预测流程

## 概念与规则

覆盖预测把站点工参 + 地形地物 + 传播模型转换为栅格化的 RSRP/SINR 图。流程分五步：数据准备、模型选择与校正、路损计算、电平与 Best Server 计算、干扰与 SINR 叠加。

数据准备：加载站表/工参表(经纬度、挂高、方位角、下倾、功率、HPBW、天线方向图)、DEM(地面高程)、DSM/clutter(地物分类，如水面/建筑/植被，各类对应不同附加损耗)，并设定栅格分辨率(城区 5m、郊区 10~25m)。

模型选择与校正：宏蜂窝常用 SPM(标准传播模型，Cost231-Hata 扩展)，5G/密集城区用 3GPP 38.901 UMa/UMi 或射线追踪。SPM 路损形式：

PL = K1 + K2·log10(d) + K3·log10(H_eff) + K4·Diffraction + K5·log10(d)·log10(H_eff) + K6·H_ue + Kclutter

其中 d 为水平距离(km)、H_eff 为有效天线高度、Diffraction 为基于 DEM 剖面算出的绕射损耗、Kclutter 为地物附加损耗。K1~K6 通过路测/MR 数据回归校正(模型 Tuning)，校正目标是预测值与实测的均值误差接近 0、标准差 ≤ 8 dB。

路损计算：对每个小区，沿每个栅格方向取 DEM 地形剖面算绕射，叠加天线水平/垂直方向图增益，得到该小区到每栅格的路损。

电平与 Best Server：RSRP = EIRP - PL - 馈线/穿透损耗 + 天线增益相关项；每栅格取 RSRP 最强小区为 Best Server。

干扰与 SINR：对每栅格，Best Server 为有用信号，其余可见小区按负载因子加权求和为干扰，SINR = S /(I + N)，N 为热噪声底(带宽相关，如 20MHz LTE 约 -101 dBm)。

## 状态与流转

预测任务状态：configured(参数就绪) → running(栅格计算) → completed(出图) → validated(路测/MR 校验通过)。模型未校正前的预测标记为 untuned，仅供方案比选；校正后标记 tuned，方可用于交付。

## 边界与特例

- 分辨率与算力权衡：5m 栅格精度高但栅格数随面积平方增长，大区域预测应分块并行；射线追踪精度最高但算力开销大，仅用于重点密集城区。
- 空载 vs 满载假设：SINR 强依赖干扰小区负载因子。规划默认按目标负载(如 50%)假设，给出"典型负载"SINR；最坏情况按 100% 负载评估边缘质量。
- 室内预测需在室外预测基础上叠加建筑穿透损耗(BPL)：玻璃幕墙 ~15dB、普通砖混 ~20dB、现代节能建筑可达 25~30dB，详见室内外策略。
- 模型外推风险：用城区校正的 K 值预测农村会失真，不同 clutter/地貌应分区校正。

## 相关
- 输出指标定义见 ./coverage-metrics.md
- 问题区识别见 ./weak-overlap-coverage.md
- 室内穿透损耗处理见 ./indoor-outdoor.md
- 工参输入来源见 ../site-planning/antenna-config.md
