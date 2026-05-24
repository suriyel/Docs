# sites API CHANGELOG

> 版本演进 + 兼容期 + 下线计划。调用方先读这里，确认该用哪个版本。

## 当前生效
- v2 — 站点与小区管理：站点 CRUD、小区无线参数（频段/PCI/方位角/下倾角/发射功率）维护与批量导入；分页改 cursor，新增批量导入接口，下倾角拆分为电下倾/机械下倾。

## 版本历史
| 版本 | 状态 | 生效日期 | 兼容期至 | 重大变更 |
|---|---|---|---|---|
| v2 | current | 2026-03-01 | — | 分页由 page/size 改为 cursor；`downtilt_deg` 拆为 `e_tilt_deg`(电下倾)+`m_tilt_deg`(机械下倾)；`freq` 重命名为 `band` 并改用 3GPP 频段号；新增 `POST /sites:batchImport` 批量导入 |
| v1 | deprecated | 2025-06-01 | 2026-09-01 | 初版：page/size 分页，单一 `downtilt_deg`，仅逐个创建站点 |

## 下线计划
- v1：2026-09-01 停止服务。迁移要点：
  - 分页 `page`/`size` → `cursor`/`limit`；
  - 小区字段 `freq`（如 `"3500MHz"`）→ `band`（3GPP 频段号，如 `"n78"`）；
  - 字段 `downtilt_deg` → 拆为 `e_tilt_deg`（电下倾）与 `m_tilt_deg`（机械下倾），迁移时旧值映射到 `e_tilt_deg`，`m_tilt_deg` 默认 0；
  - 批量建站从「循环单建」改用 `POST /sites:batchImport`。
  - 破坏性变更记录见 ../../../decisions/0008-sites-api-v2.md（如适用）。
