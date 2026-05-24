---
title: 弱覆盖与重叠覆盖识别
scenario: coverage-planning
tags: [domain, coverage-planning]
status: stable
updated: 2026-05-24
---

# 弱覆盖与重叠覆盖识别

## 概念与规则

覆盖问题主要两类：弱覆盖(信号到不了)与重叠覆盖/过覆盖(信号太多互相干扰)。两者判据不同、处置相反，需在预测栅格上分别识别。

弱覆盖(Weak Coverage)：栅格 Best Server RSRP < 覆盖门限(默认 -110 dBm，城区数据业务 -105 dBm)。连片弱覆盖栅格构成覆盖空洞。识别后计算弱覆盖面积占比(弱覆盖栅格数 / 规划区有效栅格数)，规划目标通常要求城区弱覆盖占比 < 5%。处置：补站、上抬下倾/降挂高纠偏、提升功率、增加扇区。

重叠覆盖(Overlap Coverage)：某栅格上 RSRP 与 Best Server 之差在门限内(典型 ≤ 6 dB)的小区数量。本平台定义重叠度 = 满足"RSRP ≥ (Best Server RSRP - 6dB) 且 RSRP ≥ -110dBm"的小区个数。重叠度 ≥ 3 即判为过度重叠(三重叠及以上)。过度重叠区导频污染严重、无明确主导小区、切换频繁(乒乓切换)、SINR 低。规划目标：城区三重叠及以上栅格占比 < 5%~10%。

过覆盖(Over-shooting)：某小区覆盖范围远超其规划蜂窝(如越过 1~2 圈邻站仍是 Best Server 或强信号)，是重叠覆盖的成因之一，多由挂高过高/下倾过小/功率过大导致。识别：统计小区作为 Best Server 或强信号栅格的最远距离，超过 1.5×ISD 判为过覆盖嫌疑。

## 状态与流转

问题区在预测后由规则引擎自动标注：normal → weak(弱覆盖) / over-overlap(过度重叠) / over-shoot(过覆盖)。标注区生成处置建议(action proposal)：weak→补盲方案，over-overlap/over-shoot→收下倾/降功率/调方位角。建议经覆盖复算验证有效后转为优化工单。

## 边界与特例

- 弱覆盖与重叠并存的"质差边缘"：RSRP 接近门限且重叠度高，单纯补站会加剧重叠，应优先理顺主导小区(收边缘站下倾)再判断是否仍需补盲。
- 6 dB 重叠窗口是经验值，深度覆盖严格场景可收紧到 3 dB，广域覆盖可放宽到 9 dB，需与切换迟滞(Hysteresis)/A3 偏置参数协同设置，否则乒乓。
- 过覆盖纠偏要全局看：单站收下倾可能在其原覆盖边缘产生新弱覆盖，必须复算并由相邻站补齐。
- 高站、湖面/江面反射、山谷波导效应会造成远距离异常强信号(超远覆盖),易引发越区同频干扰，需结合地形剖面专项排查。

## 相关
- 重叠/弱覆盖判据所用指标见 ./coverage-metrics.md
- 下倾/方位角调整手段见 ../site-planning/antenna-config.md
- 重叠区 MOD3 同频干扰联动见 ../frequency-pci-neighbor/pci-planning.md
- 切换迟滞/A3 偏置与邻区见 ../frequency-pci-neighbor/neighbor-planning.md
