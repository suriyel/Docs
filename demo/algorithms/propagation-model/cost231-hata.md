---
title: COST231-Hata 路径损耗模型
scenario: propagation-model
tags: [algorithm, propagation-model]
status: stable
updated: 2026-05-24
---

# COST231-Hata 路径损耗模型

COST231-Hata 是 Okumura-Hata 向 1500～2000 MHz 的扩展，用于 DCS1800、UMTS2100 与部分 LTE 中频段的宏蜂窝预测，结构与 Hata 一致但更换了频率系数并新增大城市修正常数 Cm。

## 输入 / 输出

- 输入：
  - 频率 f（MHz，1500 ≤ f ≤ 2000）
  - 基站有效天线高度 h_b（m，30 ≤ h_b ≤ 200）
  - 终端天线高度 h_m（m，1 ≤ h_m ≤ 10）
  - 收发水平距离 d（km，1 ≤ d ≤ 20）
  - 环境类型 env ∈ {metropolitan（大城市/密集城区）, medium_small（中小城市/郊区）}
- 输出：中值路径损耗 PL（dB），单点标量或与栅格对齐的数组。

## 思路

公式骨架与 Hata 相同，但常数项与频率系数变化，并以 Cm 区分环境：

```
PL = 46.3 + 33.9·log10(f) − 13.82·log10(h_b) − a(h_m)
     + (44.9 − 6.55·log10(h_b))·log10(d) + Cm
```

终端高度修正因子（与 Hata 中小城市式一致）：

```
a(h_m) = (1.1·log10(f) − 0.7)·h_m − (1.56·log10(f) − 0.8)
```

环境修正常数：

```
Cm = 3 dB   # metropolitan（大城市/密集城区）
Cm = 0 dB   # medium_small（中小城市/郊区/开阔地）
```

整体伪代码：

```
function cost231_hata(f, h_b, h_m, d, env):
    assert 1500 <= f <= 2000 and 1 <= d <= 20
    logf = log10(f)
    a = (1.1*logf - 0.7)*h_m - (1.56*logf - 0.8)
    Cm = 3 if env == "metropolitan" else 0
    pl = 46.3 + 33.9*logf - 13.82*log10(h_b) - a \
         + (44.9 - 6.55*log10(h_b))*log10(d) + Cm
    return pl
```

相比 Hata，频率截距由 69.55/26.16 改为 46.3/33.9，使 1800/2100 MHz 频段的损耗预测更准；同等距离下 2100 MHz 比 900 MHz 高出约 8～10 dB，符合实测的频率越高损耗越大规律。

## 复杂度

- 时间：单点 O(1)；N 个栅格批量 O(N)。
- 空间：单点 O(1)；批量 O(N)，可按瓦片流式处理使常驻内存 O(1)。

## 边界与取舍

- 频段边界：严格适用 1500～2000 MHz。低于 1500 MHz 用 okumura-hata.md；高于 2000 MHz（如 2600 MHz、3.5 GHz n78）超出标定范围，工程上偶尔外推但偏差增大，推荐改射线追踪或本地校正后使用。
- Cm 只有两档，无法细分城区密度梯度；密集高楼区的实际损耗更高，建议配合 model-calibration.md 增加地物分类修正项。
- 同样只给中值，阴影衰落余量在 RSRP 阶段叠加。
- 与 Hata 共享 h_b 有效高度与 d ≥ 1 km 近场限制；切换频段时模型选择应由频率自动路由，避免人为用错频段系数。
- 数值上 log10(h_b) 在 h_b=1 时为 0 会异常放大损耗，须钳制 h_b ≥ 30 m 的有效高度下限或按规范回退到平地假设。
