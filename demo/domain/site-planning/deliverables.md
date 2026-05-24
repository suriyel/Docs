---
title: 规划成果交付物
scenario: site-planning
tags: [domain, site-planning]
status: stable
updated: 2026-05-24
---

# 规划成果交付物

## 概念与规则

规划成果是站点规划阶段的最终输出，需同时满足建设施工、网络配置与归档复核三类下游使用者。本平台交付物分为四类：站点工程数据、工参表、覆盖/干扰图件、GIS 矢量与施工图。

站表(Site List)：站点级清单，字段含站点编号(eNodeB ID/gNB ID)、站名、经纬度(WGS-84，小数点后 6 位)、建站方式(新建/共址)、挂高、产权属性、传输/电源条件、规划状态。一站一行，是其它交付物的主键来源。

工参表(Engineering Parameter Table)：扇区级清单，每扇区一行，含 Cell ID、PCI、频段/频点(EARFCN/NR-ARFCN)、带宽、方位角、机械下倾、电下倾、天线型号与 HPBW、发射功率、TAC、邻区列表引用、PRACH 根序列索引等。工参表是网管开站配置的直接数据源，字段口径须与设备厂商模板对齐。

覆盖/干扰图件：基于覆盖预测输出的栅格图，至少包含 RSRP 覆盖图(门限 -110 dBm)、SINR 质量图、重叠覆盖图、MOD3 干扰图、最佳服务小区(Best Server)图。图件标注图例、门限、预测分辨率(典型 5m/10m 栅格)与传播模型。

GIS 矢量与施工图：KMZ/Shapefile 格式的站点点位、扇区瓣图(按方位角/HPBW 绘制)、规划区边界，供 GIS 平台叠加；以及 CAD(DWG)天面布置图、抱杆图供施工。

## 状态与流转

交付物随规划状态推进生成：规划站 approved 后生成草稿交付物(draft) →(覆盖/干扰复核通过) 定稿(released) →(评审会签) 归档(archived)。任一站点工参变更触发其所在交付包回退到 draft 并重新生成相关图件，保证站表/工参表/图件三者一致。

## 边界与特例

- 坐标系必须统一为 WGS-84 经纬度，若源数据为地方平面坐标(如 CGCS2000/Gauss-Kruger 投影带)需先转换并记录转换参数，否则点位偏移可达数十米。
- 工参表中 PCI/PRACH/邻区/频点属于频率与邻区规划阶段产出，站点规划交付物只是汇总引用，其规划口径以 frequency-pci-neighbor 场景为准，避免重复定义造成不一致。
- 覆盖图件依赖覆盖预测，本场景只负责汇编与归档；预测模型/分辨率/门限定义在 coverage-planning 场景，图件须注明所用模型版本以便复现。
- 交付包应做版本管理(随 git 增量)，每次规划批次形成一个可追溯版本，避免新旧站表混用。

## 相关
- 站表/工参字段来源见 ./site-selection.md、./antenna-config.md
- 覆盖/干扰图件的指标与门限见 ../coverage-planning/coverage-metrics.md、../coverage-planning/prediction-workflow.md
- 工参表中 PCI/邻区/PRACH 字段口径见 ../frequency-pci-neighbor/overview.md
