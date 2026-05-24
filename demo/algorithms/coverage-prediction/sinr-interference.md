---
title: SINR 与干扰矩阵计算
scenario: coverage-prediction
tags: [algorithm, coverage-prediction]
status: stable
updated: 2026-05-24
---

# SINR 与干扰矩阵计算

SINR（Signal to Interference plus Noise Ratio）计算在 RSRP 矩阵之上，对每个栅格选定服务小区为信号、同频其他小区为干扰，在线性功率（mW）域非相干求和，叠加热噪声后得到信干噪比（dB），是评估吞吐与小区边缘质量的核心指标，并产出同频干扰矩阵供频率/PCI 规划参考。

## 输入 / 输出

- 输入：
  - 稀疏 RSRP 矩阵 RSRP[g][c]（dBm，来自 rsrp-computation.md）
  - 每小区频段/频点 freq[c]（判定同频干扰）
  - 系统带宽 BW、噪声系数 NF、负载因子 load[c]（活跃干扰占比）
  - 服务小区映射（来自 best-server.md，或在本步内以最强者临时定）
- 输出：
  - 每栅格 SINR（dB）矩阵
  - 小区间同频干扰矩阵 IM[i][j]：小区 i 对 j 的覆盖区造成的干扰栅格数/平均干扰电平，供资源分配评估冲突

## 思路

对每栅格：服务小区电平转 mW 为 S，同频其他候选转 mW 加权（按负载）求和为 I，加热噪声 N，SINR = S/(I+N)。

```
function compute_sinr(rsrp, candidates, freq, load, BW, NF):
    N_mW = dbm_to_mw(thermal_noise(BW, NF))     # −174 + 10log10(BW) + NF
    for g in grid:
        serv = best_server[g]
        S = dbm_to_mw(rsrp[g][serv])
        I = 0
        for c in candidates[g]:
            if c == serv: continue
            if freq[c] == freq[serv]:           # 仅同频干扰
                I += load[c] * dbm_to_mw(rsrp[g][c])
                IM[c][serv] += 1                # 累计干扰贡献到矩阵
        sinr_lin = S / (I + N_mW)
        SINR[g]  = 10*log10(sinr_lin)           # 回 dB 域
    return SINR, IM
```

热噪声功率：

```
N_dBm = −174 + 10·log10(BW_Hz) + NF
```

异频/异频段小区不计入干扰（落到邻道抑制比之外）；负载因子 load 模拟非满负荷网络的实际干扰比例（空载 load→0，满载 load→1）。

## 复杂度

- 时间：每栅格遍历 K 候选做 dBm→mW 转换与累加 O(K)；全图 O(W·H·K)。干扰矩阵 IM 为小区对级别，规模 O(M²) 稀疏存储，仅记录有重叠的对。
- 空间：SINR 图 O(W·H)；干扰矩阵稀疏 O(E)（E 为有同频重叠的小区对数，远小于 M²）。

## 边界与取舍

- 域转换不可省：必须 dBm → mW 求和再 → dB，dB 域直接相加是错误的（功率不能对数相加）。
- 相干 vs 非相干：工程预测用非相干功率求和，忽略多径相位，足够规划用；链路级仿真才需相干。
- 负载假设敏感：SINR 强依赖 load 假设，规划常给满载（最坏）与典型负载两套图分别评估边缘与均值。
- 干扰列表完整性：候选裁剪 K 太小会漏远处同频强干扰，使 SINR 偏乐观；应按电平阈值而非纯距离截断，呼应 rasterization.md 的 K 选取。
- 同频判定粒度：5G 同频但不同 SSB 波束的干扰需按波束方向细化，简化模型按频点同频即计入。
- 干扰矩阵 IM 是 frequency-assignment.md 与 pci-assignment.md 的关键输入：重叠越强的小区对越应错开频率/避免 PCI 混淆。
