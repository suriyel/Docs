---
title: 传播模型校正（CW 路测最小二乘拟合）
scenario: propagation-model
tags: [algorithm, propagation-model]
status: stable
updated: 2026-05-24
---

# 传播模型校正（CW 路测最小二乘拟合）

模型校正用本地 CW（连续波）路测数据回归修正经验模型的参数，消除标准 Hata/COST231 公式在特定城市/频段上的系统性偏差。本质是把路损公式写成「参数线性组合」，对实测点做最小二乘拟合，使预测 RMSE 最小化。

## 输入 / 输出

- 输入：
  - CW 路测样本集 samples[]：每条含位置（→ 收发距离 d、有效挂高 h_b）、实测接收电平 RxLev（dBm）、地物类型
  - 已知发射参数：EIRP、馈线/天线增益（用于把 RxLev 反算为实测 PL_meas = EIRP + G − RxLev）
  - 待校正模型基线（Hata 或 COST231）及可调参数集合
- 输出：
  - 校正后参数 {A'（截距）, B'（距离斜率）, 各地物修正 K_clutter[]}
  - 拟合质量指标：RMSE、均值误差 μ、标准差 σ（阴影衰落估计）、样本数

## 思路

把路损模型整理为对参数的线性形式 PL = A + B·log10(d) + Σ K_c·I_clutter，构造设计矩阵 X 做正规方程或 QR 求最小二乘解。

```
function calibrate(samples, model_base):
    # 1. 实测路损 = EIRP + 增益 − 实测电平
    y = [eirp + gain - s.RxLev for s in samples]      # 向量 m×1
    # 2. 设计矩阵：每行 [1, log10(d), onehot(clutter)...]
    X = []
    for s in samples:
        row = [1.0, log10(s.d)] + onehot(s.clutter)
        X.append(row)
    # 3. 数据清洗：剔除 LOS/NLOS 误标、近场 d<min、离群点(>3σ)
    X, y = drop_outliers(X, y)
    # 4. 最小二乘解（正规方程 / QR 分解更数值稳定）
    beta = solve_lstsq(X, y)          # beta = [A', B', K_c...]
    # 5. 残差与指标
    resid = y - X·beta
    rmse  = sqrt(mean(resid^2))
    sigma = std(resid)                # 阴影衰落标准差
    return beta, rmse, sigma
```

正规方程闭式解 β = (XᵀX)⁻¹ Xᵀy；工程上优先 QR/SVD 避免 XᵀX 病态。可对 B'（斜率）设物理约束 20～40 dB/decade 做带约束最小二乘，防止样本不足时拟合出非物理斜率。

## 复杂度

- 时间：设样本数 m、参数数 p（通常 p ≤ 10）。构造 XᵀX 为 O(m·p²)，求解 O(p³)；整体 O(m·p² + p³)，p 很小时近似 O(m)。
- 空间：设计矩阵 O(m·p)，正规方程矩阵 O(p²)；可分块累加 XᵀX 使常驻 O(p²)。

## 边界与取舍

- 样本质量决定一切：路测点需覆盖各距离段与各地物类型，分布偏斜会让斜率/截距拟合到局部；建议每地物类至少数百样本。
- 过拟合 vs 欠拟合：自由参数越多越贴合训练集但泛化差。常见做法是只放开 A'、B' 与少数地物修正，其余沿用标准值。
- 数值稳定：XᵀX 在共线特征（如 log10(d) 与某地物高度相关）下病态，用 QR/SVD 或加岭回归正则项 λ。
- 验证集与指标门槛：交付要求校正后 RMSE 通常 ≤ 8 dB、μ 接近 0；用独立验证集而非训练集评估，避免自欺。
- 与模型选型联动：若调好斜率仍 RMSE 偏高，说明经验模型不适用该场景，应升级到 ray-tracing.md 而非继续堆参数。
- 输出的 σ 直接作为 rsrp-computation.md 的阴影衰落标准差输入，闭环到覆盖概率计算。
