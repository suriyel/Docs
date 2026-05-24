---
title: Okumura-Hata 路径损耗模型
scenario: propagation-model
tags: [algorithm, propagation-model]
status: stable
updated: 2026-05-24
---

# Okumura-Hata 路径损耗模型

Okumura-Hata 是把 Okumura 实测曲线公式化的宏蜂窝经验模型，适用频段 150～1500 MHz，给定频率、基站挂高、终端高度与收发水平距离即可 O(1) 算出中值路径损耗，是全网批量覆盖预测最常用的内核之一。

## 输入 / 输出

- 输入：
  - 频率 f（MHz，150 ≤ f ≤ 1500）
  - 基站有效天线高度 h_b（m，30 ≤ h_b ≤ 200），由挂高加上相对周边地面的高差得到
  - 终端天线高度 h_m（m，1 ≤ h_m ≤ 10）
  - 收发水平距离 d（km，1 ≤ d ≤ 20）
  - 地物类型 area ∈ {urban, suburban, open}
- 输出：中值路径损耗 PL（dB），单点标量；批量调用时输出与栅格一一对应的 PL 数组。

## 思路

模型核心是城区基准损耗加上对郊区/开阔地的修正。城区公式：

```
A = 69.55 + 26.16·log10(f) − 13.82·log10(h_b)
B = 44.9 − 6.55·log10(h_b)
PL_urban = A + B·log10(d) − a(h_m)
```

其中 a(h_m) 是终端高度修正因子，分大/中小城市：

```
# 中小城市
a(h_m) = (1.1·log10(f) − 0.7)·h_m − (1.56·log10(f) − 0.8)
# 大城市，f ≥ 300 MHz
a(h_m) = 3.2·(log10(11.75·h_m))^2 − 4.97
```

郊区与开阔地在城区结果上做减法修正：

```
PL_suburban = PL_urban − 2·(log10(f/28))^2 − 5.4
PL_open     = PL_urban − 4.78·(log10(f))^2 + 18.33·log10(f) − 40.94
```

整体伪代码：

```
function okumura_hata(f, h_b, h_m, d, area, city_size):
    assert 150 <= f <= 1500 and 1 <= d <= 20
    logf = log10(f)
    if city_size == "large" and f >= 300:
        a = 3.2 * (log10(11.75 * h_m))^2 - 4.97
    else:
        a = (1.1*logf - 0.7)*h_m - (1.56*logf - 0.8)
    A = 69.55 + 26.16*logf - 13.82*log10(h_b)
    Bc = 44.9 - 6.55*log10(h_b)
    pl = A + Bc*log10(d) - a
    if area == "suburban":
        pl -= 2*(log10(f/28))^2 + 5.4
    elif area == "open":
        pl -= 4.78*logf^2 - 18.33*logf + 40.94
    return pl
```

距离指数 B/10 决定路损斜率（典型约 3.5～4，对应 35～40 dB/十倍程），是后续校正主要调整的对象。

## 复杂度

- 时间：单点 O(1)（仅常数次 log 与乘加）；对 N 个栅格批量求值 O(N)。
- 空间：单点 O(1)；批量 O(N) 存放输出（按瓦片可流式处理，常驻内存 O(1)）。

## 边界与取舍

- 频段越界：f > 1500 MHz 不可直接外推，应改用 COST231-Hata 或射线追踪，否则系统性低估损耗。
- 近场退化：d < 1 km 时模型失准（log10(d) → 负值导致 PL 偏小），微站/室分场景不适用，需设最小距离地板或换模型。
- h_b 取「有效高度」而非绝对挂高：站点位于山顶或谷底时必须用 DEM 计算相对地面高差，否则误差可达十几 dB。
- 模型给的是中值，不含阴影衰落标准差（典型 6～8 dB）；覆盖概率计算需在 RSRP 阶段叠加对数正态阴影余量。
- 与 model-calibration.md 配合：A（截距）、B（斜率）、地物修正项均可作为回归自由变量本地修正。
