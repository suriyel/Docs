---
title: RSRP 逐栅格计算
scenario: coverage-prediction
tags: [algorithm, coverage-prediction]
status: stable
updated: 2026-05-24
---

# RSRP 逐栅格计算

RSRP（Reference Signal Received Power，参考信号接收功率）逐栅格计算把每个栅格对每个候选小区的链路预算落实为接收电平（dBm）：从小区 EIRP 出发，减去路径损耗，叠加收发天线增益与阴影衰落，再换算到单个 RE 上的参考信号功率。它是 SINR 与最佳服务小区判定的输入。

## 输入 / 输出

- 输入：
  - 栅格 g 及其候选小区集 candidates[g]
  - 每小区：EIRP（dBm，总发射功率含天线增益）、天线方向图（水平/垂直）、机械+电下倾、频段、系统带宽对应的 RE 数
  - 传播模型句柄（Hata/COST231/射线追踪）、阴影衰落标准差 σ
  - DEM（计算有效挂高、俯仰角）
- 输出：每栅格、每候选小区的 RSRP 值（dBm）；组织为稀疏矩阵 RSRP[g][c]，仅存候选对。

## 思路

逐链路计算链路预算。关键是把 EIRP 折算到单 RE，并叠加由几何决定的方向图增益与路损。

```
function compute_rsrp(g, cands, model, dem):
    out = {}
    for c in cands:
        d   = haversine(c.pos, g.pos)              # 水平距离 km
        hb  = c.height + dem.delta(c.pos, g.pos)   # 有效挂高
        # 1. 路径损耗（按频段路由模型）
        pl  = model.path_loss(c.freq, hb, h_m=1.5, d, clutter(g))
        # 2. 天线增益：方位角 + 俯仰角（含下倾）查方向图
        az  = bearing(c.pos, g.pos)
        el  = elevation_angle(c, g, dem)
        g_ant = c.pattern.gain(az - c.azimuth, el + c.downtilt)  # dBi 相对
        # 3. 阴影衰落余量（中值预测时取 0；覆盖概率用 σ 折算余量）
        shadow = 0                                   # 或 z·σ 给定置信度
        # 4. EIRP 折算到单 RE：总功率 − 10log10(RE 数)
        rsrp = c.eirp - 10*log10(c.n_re) + g_ant - pl - shadow
        out[c] = rsrp
    return out
```

链路预算核心等式：

```
RSRP = EIRP_per_RE + G_ant(az,el) − PL − L_penetration − Shadow
EIRP_per_RE = EIRP_total − 10·log10(N_RE)
```

其中 N_RE 为带宽内参考信号占用的资源元素数（如 20 MHz LTE 100 RB → 1200 子载波），把宽带总功率摊到单 RE 才是 RSRP 定义。穿透损耗 L_penetration 按室内/车载场景叠加（典型 15～20 dB）。

## 复杂度

- 时间：每栅格 K 个候选，每候选含一次路损求值与方向图查表（O(1)）→ 单栅格 O(K)；全图 O(W·H·K)。
- 空间：稀疏 RSRP 矩阵 O(W·H·K)，按瓦片流式可常驻 O(TILE²·K)。

## 边界与取舍

- dBm 与 mW 不可混加：RSRP 在 dB 域做加减；后续 SINR 求和必须先转 mW 线性域，见 sinr-interference.md。
- 单 RE 折算易错：忘记 −10log10(N_RE) 会把 RSRP 高估 30 dB；不同带宽 N_RE 不同，需随频段配置。
- 方向图角度约定：水平用相对方位角（az − 天线主瓣方位），垂直需把电下倾与机械下倾叠加再查，符号错会把覆盖打到天上。
- 阴影衰落：中值图取 shadow=0；做边缘覆盖率（如 95%）时按 z·σ（z=1.645）扣减余量，σ 来自 model-calibration.md。
- 弱信号截断：RSRP 低于接收机灵敏度（如 −124 dBm）的候选可剔除，减小下游 SINR 求和规模。
