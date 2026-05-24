---
title: 导入现网工参套路
scenario: import-omc-params
tags: [playbook]
status: stable
owners: ['@ran-planning']
updated: 2026-05-24
---

# 导入现网工参套路

> 一句话：对接 OMC 北向接口拉取现网站点/小区工参，经字段映射、增量同步、落库 PostGIS 到入库后校验，把现网真实工参作为规划基线接入平台。

## 适用场景

需要把运营商网管系统（OMC）里的现网工参（站点经纬度、小区方位角/下倾、频点/PCI、发射功率、启停状态）周期性同步进规划库时用：新建站选址避开现网同频干扰、扩容参考现网负荷、覆盖评估叠加现网小区都依赖这份基线。接口为只读拉取，规划平台不回写现网。

不适用：一次性人工导入少量站点（直接走站点 API 录入即可）；规划方案下发现网（由独立工程流程承接，不在本套路范围）。

## 步骤

1. [ ] 读接口契约：通读 `../../apis/external/omc-import/usage.md`（鉴权、增量游标、字段映射表、配额）与 `examples.md`（令牌获取、增量拉取、401/429/410 处理的真实 JSON）。这是字段、单位、错误码的唯一权威来源。

2. [ ] 配凭据与鉴权：OMC-NBI 用 OAuth2 客户端凭据模式，`client_id`/`client_secret` 存配置中心 `vendor.omc.oauth.*`，按地市网管实例隔离，禁止硬编码（遵循 `../../rules/security.md`）。同步层先 `POST /oauth/token` 换 `access_token`（1 小时有效），把刷新逻辑集中到拦截器，业务调用收 `401 TOKEN_EXPIRED` 自动刷新并重试一次。

3. [ ] 实现字段映射层：按 usage.md 的映射表把 OMC 字段映射到我方规划库字段，落在同步层映射器（如 `omc-sync/mapper/`），重点处理三个单位/制式陷阱——`maxTxPower` 为 0.1dBm 需 /10 得 dBm；4G `eTilt`+`mTilt` 合并为 `cell.totalTilt`；4G/5G 用 `enbId`/`gnbId` 与 `cellLcr`/`nrCellId` 区分，PCI 取值范围 4G 与 5G（0-1007）不同，别串。经纬度统一从 WGS84 入库为 CGCS2000。

4. [ ] 实现增量同步：以 `lastModifiedSince` 时间戳 + `cursor` 游标拉取，首次全量、之后增量，建议每 15 分钟一轮。`modifiedTime` 为 UTC，比较前统一转 UTC 避免 +08:00 时区误差导致漏拉/重拉；落库后记录本批最大 `modifiedTime` 作为下次起点。翻页直到 `hasMore=false`。`status=DELETED` 必须做软删除（拆站/退服），不得漏处理，否则规划库残留幽灵小区。

5. [ ] 落库 PostGIS：所有空间写入必须经 `geo-data-service` 的 `SpatialRepository` 封装层，禁止业务方拼裸 SQL 直连，遵循 `../../architecture/third-party-usage/postgis.md`。站点几何列声明 SRID=4326、入库前 `ST_IsValid` 校验（无效几何 `ST_MakeValid` 或拒绝）；批量入库（万级以上）走 `COPY ... FROM STDIN`（二进制 WKB），比逐条 INSERT 快 40 倍以上；建表/加索引统一走 Flyway 迁移脚本 `db/migration/`，不在运行期 `CREATE INDEX`。

6. [ ] 处理限流与游标失效：业务接口 30 QPS、单页最大 500 条，`429` 按 `Retry-After` 退避重试（最多 3 次）并调小 `pageSize`/降低翻页并发，避免冲击现网网管；`410 CURSOR_EXPIRED`（割接后基线变更）丢弃当前游标，回退按 `lastModifiedSince` 重拉本批，必要时触发一次全量对账。避开夜间割接窗口（02:00-04:00）。

7. [ ] 入库后校验与审计：对账拉取条数与入库条数、抽检经纬度落在规划区范围内、方位角 0-360、下倾合并值合理、功率换算无异常；软删除记审计日志可回溯。校验失败应告警而非静默丢弃。

8. [ ] 补测试与文档登记：按 `../../rules/testing.md` 加映射单测（覆盖单位换算、下倾合并、DELETED 软删、令牌过期重试、时区转换）与一条增量同步集成测试；接口对接变更登记到 `../../apis/external/omc-import/CHANGELOG.md`。

## 检查清单

- [ ] OAuth2 凭据存配置中心、按实例隔离、不硬编码；401 自动刷新重试，刷新逻辑集中不散落。
- [ ] 字段映射三陷阱已处理：功率 /10、下倾电+机合并、4G/5G 标识与 PCI 范围不串；经纬度入库为 CGCS2000。
- [ ] 增量同步以 UTC 时间戳+游标推进，记录最大 modifiedTime；`status=DELETED` 做软删除不漏。
- [ ] 落库经 geo-data-service 封装，SRID=4326、`ST_IsValid` 校验、批量走 COPY、索引走 Flyway。
- [ ] 429 退避重试、410 回退重拉/全量对账，避开割接窗口。
- [ ] 入库后对账与范围/取值校验通过，软删除有审计。
- [ ] 映射单测与增量同步集成测试通过；CHANGELOG 已记，`check_docs.py` 无 ERROR。
