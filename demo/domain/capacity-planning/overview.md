---
title: 容量规划 概述
scenario: capacity-planning
tags: [domain, capacity-planning]
status: stable
owners: ['@ran-planning']
updated: 2026-05-24
---

# 容量规划 概述

## 领域概念

- 话务模型(Traffic Model)：把用户行为(用户数、渗透率、单用户业务量、忙时集中度)转换为小区需承载的业务量(流量/激活用户数)的假设集合,是容量规划的输入基线。
- PRB(Physical Resource Block，物理资源块)：LTE/NR 频域调度最小单元,1 PRB = 12 子载波。20MHz LTE 含 100 个 PRB,100MHz NR(30kHz SCS)含 273 个 PRB。
- PRB 利用率(PRB Utilization)：忙时已用 PRB 占可用 PRB 的比例,是衡量小区负载与是否拥塞的核心 KPI。
- 频谱效率(SE, Spectral Efficiency)：单位带宽承载的比特率(bit/s/Hz),由 SINR 经香农/MCS 映射得到,决定单 PRB 能搬多少数据。
- 容量缺口(Capacity Gap)：预测业务需求超过小区可提供容量的差额,触发扩容。
- 扩容(Expansion)：通过载波聚合、增频、增扇区、新建分流站等提升容量的动作。

## 主链路

输入用户/业务预测 → 建立话务模型(渗透率、单用户忙时流量、忙时占比) → 按覆盖预测的 SINR 分布映射频谱效率,估算各小区可提供容量 → 计算各小区预测 PRB 利用率与可承载用户数/吞吐 → 对比需求识别容量缺口 → 命中扩容门限的小区生成扩容方案(增频/CA/增扇区/分流) → 反馈到站点与频率规划。

关键分支:利用率超门限且有频谱资源→增频/载波聚合;无频谱→增扇区或新建分流站;边缘吞吐不达标但负载不高→属覆盖/质量问题,回 coverage-planning。

## 本场景文档
- traffic-model.md   话务模型
- prb-utilization.md   PRB 利用率与负载
- user-throughput-estimation.md   用户数与吞吐估算
- expansion-trigger.md   扩容触发与策略
