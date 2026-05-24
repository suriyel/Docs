---
title: RSRP/RSRQ/SINR 指标定义
scenario: coverage-planning
tags: [domain, coverage-planning]
status: stable
updated: 2026-05-24
---

# RSRP/RSRQ/SINR 指标定义

## 概念与规则

覆盖质量用一组下行无线指标量化，规划与优化均以其为判据。核心三项为 RSRP、RSRQ、SINR(4G LTE)，5G NR 对应 SS-RSRP、SS-RSRQ、SS-SINR(基于 SSB)。

RSRP(Reference Signal Received Power，参考信号接收功率)：每个 RE(资源元素)上参考信号的线性平均功率，单位 dBm，反映"信号强弱"，由路损主导，与负载无关。典型取值范围 -44 dBm(极近)~ -140 dBm(极弱)。常用门限：

- RSRP ≥ -85 dBm：优，近点/室内强覆盖。
- -85 ~ -105 dBm：良，城区数据业务可用。
- -105 ~ -110 dBm：边缘可用(覆盖判定门限，本平台默认 -110 dBm)。
- < -110 dBm：弱覆盖，判为覆盖空洞或边缘。

RSRQ(Reference Signal Received Quality，参考信号接收质量)：RSRQ = N × RSRP / RSSI，N 为带宽 RB 数。反映信号占总接收功率(含干扰+噪声)的比例，单位 dB，受负载影响(高负载时 RSSI 升高、RSRQ 下降)。典型范围 -3 dB(优)~ -19.5 dB(差)，一般以 RSRQ ≥ -15 dB 作为可接入门限。

SINR(Signal to Interference plus Noise Ratio，信干噪比)：有用信号功率与(干扰+噪声)功率之比，单位 dB，直接决定可用调制编码(MCS)与吞吐。门限参考：

- SINR ≥ 20 dB：可用 256QAM 高阶调制，速率最高。
- 10 ~ 20 dB：良好。
- 0 ~ 10 dB：一般，速率受限。
- -3 ~ 0 dB：边缘可解调(本平台边缘 SINR 门限 -3 dB)。
- < -3 dB：基本不可用，多由重叠覆盖/MOD3 干扰导致。

## 状态与流转

指标在不同数据源上口径不同：预测值(仿真栅格)用于规划期判定；MR(测量报告)与路测(DT)用于现网验证与模型校正；网管 KPI(如平均 RSRP、SINR 分布)用于运维监控。规划闭环为：预测 → 开站 → 路测/MR 验证 → 偏差回灌校正模型 → 复算。

## 边界与特例

- RSRP 强不代表 SINR 好：在多站强信号重叠区(过覆盖)，RSRP 很高但相互干扰使 SINR 反而很差，这是重叠覆盖问题的典型特征，需结合两指标联合判断。
- RSRP 与 SINR 解耦定位问题：弱覆盖看 RSRP(补盲)，质差但 RSRP 不弱则看 SINR/重叠(调下倾、理顺主导小区)。
- 5G SS-SINR 基于 SSB 波束测量，与 LTE 全带 SINR 不可直接比较；Massive MIMO 波束赋形会显著抬升服务波束 SINR。
- RSRQ 随负载漂移，规划期空载预测的 RSRQ 偏乐观，现网满载时会变差，做接入门限判定时应预留余量。

## 相关
- 这些指标如何在预测中计算见 ./prediction-workflow.md
- 重叠/弱覆盖的 RSRP+SINR 联合判据见 ./weak-overlap-coverage.md
- MOD3 干扰对 SINR 的影响见 ../frequency-pci-neighbor/pci-planning.md
