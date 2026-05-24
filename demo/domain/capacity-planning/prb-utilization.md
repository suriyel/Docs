---
title: PRB 利用率与负载
scenario: capacity-planning
tags: [domain, capacity-planning]
status: stable
updated: 2026-05-24
---

# PRB 利用率与负载

## 概念与规则

PRB(Physical Resource Block) 是 LTE/NR 频域调度最小单元,1 PRB 占 12 个子载波。可用 PRB 数由带宽与子载波间隔(SCS)决定:

- LTE 20MHz(15kHz SCS):100 PRB;10MHz:50 PRB。
- 5G NR 100MHz(30kHz SCS):273 PRB;NR 100MHz(60kHz):135 PRB。

PRB 利用率(PRB Utilization)= 忙时已调度 PRB 数 / 可用 PRB 数,是负载与拥塞的核心 KPI。利用率越高,可用资源越少,用户排队、时延上升、单用户速率下降。

利用率与承载量的关系:一个小区能搬的比特数 ≈ 可用 PRB × 每 PRB 比特数,而每 PRB 比特数由该用户 SINR 对应的频谱效率(SE,bit/s/Hz)决定:

- SINR ≈ 0 dB → SE ≈ 1 bit/s/Hz(QPSK 低码率)。
- SINR ≈ 10 dB → SE ≈ 2.5~3 bit/s/Hz(16QAM)。
- SINR ≈ 20 dB → SE ≈ 5~6 bit/s/Hz(256QAM)。

因此同样的流量需求,边缘用户(低 SINR)消耗的 PRB 远多于中心用户。容量规划计算 PRB 利用率时,要按覆盖预测得到的小区内 SINR 分布加权,而非用单一平均 SE。

预测 PRB 利用率:

利用率 = Σ(各用户/各栅格流量需求 / 该处单 PRB 速率) / 可用 PRB

## 状态与流转

利用率负载分级(忙时):

- < 50%:轻载,容量充裕。
- 50%~70%:中载,健康运行区间。
- 70%~85%:重载,进入扩容观察期(扩容触发门限典型 70% 或 80%)。
- > 85%~90%:拥塞,用户感知明显下降,须扩容。

流转:小区负载状态 light → normal → heavy(触发扩容评估)→ congested(扩容优先级高)。扩容实施后利用率回落到 normal,完成闭环。

## 边界与特例

- 上下行分别评估:数据业务下行先到瓶颈,但上行受 UE 发射功率受限,边缘/室内上行可能先拥塞;TDD 还受时隙配比约束(上行时隙少则上行 PRB 天然受限)。
- 控制信道开销:PDCCH/参考信号/SSB/CSI-RS 等占用部分资源,实际可用于业务的 PRB 小于理论总数(开销 10%~25%),估算需扣除。
- 利用率高 ≠ 一定要扩容:若高利用率伴随低 SINR(质差),应先优化覆盖/干扰提升 SE,可能比扩容更划算。
- 平均利用率掩盖突发:5 分钟粒度均值低但秒级峰值拥塞,重点小区应看峰值与时延 KPI。

## 相关
- SINR 与频谱效率来源见 ../coverage-planning/coverage-metrics.md
- 流量需求输入见 ./traffic-model.md
- 利用率门限触发的扩容动作见 ./expansion-trigger.md
