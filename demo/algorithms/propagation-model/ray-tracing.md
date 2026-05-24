---
title: 射线追踪确定性传播模型
scenario: propagation-model
tags: [algorithm, propagation-model]
status: stable
updated: 2026-05-24
---

# 射线追踪确定性传播模型

射线追踪是基于几何光学（GO）与一致性绕射理论（UTD）的确定性模型：把电波抽象为从发射点出发、经建筑面反射与边缘绕射后到达接收点的多条射线，叠加各路径的复电场得到接收功率，适用于经验模型失准的密集城区、街道峡谷与微站场景，精度高但开销大。

## 输入 / 输出

- 输入：
  - 发射点坐标 Tx(x,y,z)、EIRP、频率 f、天线方向图
  - 接收栅格点集合 Rx[]（密集城区典型 5e4～2e5 点）
  - 3D 矢量地物：建筑多边形带高度（DSM 或矢量楼块），各面材质（介电常数 εr、电导率 σ）
  - 最大反射阶数 R_max（典型 2～3）、最大绕射阶数 D_max（典型 1）
- 输出：每个 Rx 点的接收功率 Pr（dBm）与等效路径损耗 PL（dB）；可选输出主径时延扩展、到达角，供 SINR/MIMO 评估。

## 思路

主流实现用「镜像源法 + 可见性剔除」枚举有效路径，再用菲涅尔反射系数与 UTD 绕射系数算每条径的衰减，最后相干或非相干合并。

```
function ray_trace(Tx, Rx_set, buildings, R_max, D_max):
    # 1. 预处理：空间索引加速求交
    bvh = build_BVH(buildings)            # 层次包围盒
    # 2. 镜像源树：对每个反射面递归生成镜像 Tx
    images = build_image_tree(Tx, buildings, R_max)
    for rx in Rx_set:
        rays = []
        # 直射径（LOS）
        if not occluded(Tx, rx, bvh): rays.add(direct_ray(Tx, rx))
        # 反射径：回溯镜像源，验证每个反射点落在面内且段不被遮挡
        for img in images:
            path = backtrace(img, rx, bvh)
            if path.valid: rays.add(reflected_ray(path))
        # 绕射径：对候选建筑边缘求 UTD
        for edge in candidate_edges(Tx, rx, bvh, D_max):
            rays.add(diffracted_ray(Tx, edge, rx))
        # 3. 合并各径复电场
        E = 0
        for r in rays:
            E += field(r)                 # 含反射系数 Γ、绕射系数 D、扩散因子
        Pr[rx] = eirp_to_power(|E|^2)
    return Pr
```

每条径衰减由自由空间扩散（1/d）、反射系数 Γ（菲涅尔，依入射角与材质 εr/σ）、绕射系数 D（UTD，依楔角与入射/绕射角）连乘构成。相干合并保留相位会产生快衰落纹理，工程上常对小尺度做空间平均输出中值。

## 复杂度

- 时间：设建筑面数 M、接收点数 N、反射阶 R。镜像源数随阶数指数增长 O(M^R)，每点求交借助 BVH 为 O(log M)。整体约 O(N · M^R · log M)；R=2、M=1e3、N=1e5 时为重负载，需 GPU/多核并行。
- 空间：BVH 索引 O(M)，镜像源树 O(M^R)，输出 O(N)；总体 O(M^R + N)。

## 边界与取舍

- 阶数与精度/成本权衡：R_max 越高捕获越多多径，但成本指数上升；城区一般 R=2、D=1 已收敛到 1～2 dB 以内，再加阶收益递减。
- 强依赖 3D 地物数据质量：楼块缺失或高度错误会直接漏算遮挡，误差远大于经验模型；数据不全区域应回退 COST231-Hata。
- 数值问题：相干合并对相位敏感，几何/频率微小误差导致干涉条纹漂移，故输出常做小尺度平均；掠射角下反射系数趋近 −1 要数值稳定处理。
- 适用范围：高价值密集区、微站、街道级规划；全网普查不用射线追踪，由经验模型承担，本模型按区域局部启用。
- 与 coverage-prediction 的接口：输出的 PL/Pr 直接喂给 rsrp-computation.md，与经验模型走同一栅格契约，便于混合预测。
