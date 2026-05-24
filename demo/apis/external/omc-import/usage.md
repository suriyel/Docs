---
title: OMC 工参导入接口使用说明
tags: [api, external, omc-import]
status: stable
updated: 2026-05-24
---

# OMC 工参导入接口使用说明

> 一句话：现网站点/小区工参由网管系统（OMC）经标准接口拉取入库，本文说明鉴权、增量同步与字段映射。

## 用途与选型

RAN 规划平台需要现网真实工参作为规划基线：新建站选址要避开现网同频干扰、扩容要参考现网负荷、覆盖评估要叠加现网小区。这些工参（站点经纬度、小区方位角/下倾角、频点/PCI、发射功率等）权威来源是运营商网管系统 OMC。我方通过 OMC 北向开放接口（OMC-NBI）周期性拉取并入库。

选用 OMC-NBI 标准 REST 接口而非导出 Excel 人工导入，因为：

- 支持增量同步，现网工参日均变更可分钟级反映到规划库；
- 字段结构化、带版本时间戳，可做变更审计与回溯；
- 覆盖 4G（eNodeB/Cell）与 5G（gNodeB/NRCell）两套网元模型。

本接口为只读拉取，规划平台不回写现网；规划方案下发由独立的工程流程承接。

## 接入

- 凭据 / 配置：OMC-NBI 采用 OAuth2 客户端凭据模式，`client_id` / `client_secret` 存配置中心 `vendor.omc.oauth.*`，按地市网管实例隔离，禁止硬编码，详见 `../../../rules/security.md`。先换取 `access_token`（有效期 1 小时）再调业务接口。
- 基本调用入口：
  - 令牌：`POST https://omc-nbi.carrier.local/oauth/token`
  - 工参查询：`GET https://omc-nbi.carrier.local/nbi/v1/cells`（支持增量游标）
- 增量同步：以 `lastModifiedSince` 时间戳 + `cursor` 游标拉取，落库后记录本次最大 `modifiedTime` 作为下次起点；首次为全量、之后为增量，建议每 15 分钟一轮。
- 基本调用：见 examples.md

## 字段映射

OMC 字段名与我方规划库不一致，由同步层做映射（节选）：

| OMC 字段 | 我方字段 | 说明 |
|---|---|---|
| `enbId` / `gnbId` | `site.bsId` | 基站标识，按制式区分前缀 |
| `cellLcr` / `nrCellId` | `cell.cellId` | 小区本地标识 |
| `longitude` / `latitude` | `site.lon` / `site.lat` | WGS84，入库统一为 CGCS2000 |
| `azimuth` | `cell.azimuth` | 方位角，单位度 |
| `eTilt` + `mTilt` | `cell.totalTilt` | 电下倾+机械下倾合并 |
| `earfcn` / `nrArfcn` | `cell.arfcn` | 频点，按制式归一 |
| `maxTxPower` | `cell.txPowerDbm` | 0.1dBm → dBm 单位换算 |

## 约束与配额

- 限流 / 配额 / SLA：业务接口 30 QPS，单页最大 500 条，需游标翻页；超限返回 `429`。令牌接口单 client 10 QPS。SLA 99%，夜间网管割接窗口（02:00-04:00）可能短暂不可用。
- 计费口径：内部网管接口，按调用量纳入网管侧审计，无外部计费，但需遵守配额避免影响现网网管性能。

## 注意事项

- 单位/制式陷阱：功率为 0.1dBm 单位需 /10；4G 下倾分电/机两字段须合并；5G PCI 取值范围 0-1007 与 4G 不同，映射别串。
- 增量删除：现网拆站/小区退服在增量里以 `status=DELETED` 体现，同步层须做软删除而非漏处理，否则规划库残留幽灵小区。
- 令牌过期：`access_token` 1 小时过期，业务调用收到 `401` 须自动刷新令牌重试一次，不要把刷新逻辑散落各处。
- 时区一致：`modifiedTime` 为 UTC，增量游标比较前统一转 UTC，避免 +08:00 时区误差导致漏拉或重复拉。
