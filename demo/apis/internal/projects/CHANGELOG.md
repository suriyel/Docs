# projects API CHANGELOG

> 版本演进 + 兼容期 + 下线计划。调用方先读这里，确认该用哪个版本。

## 当前生效
- v2 — 规划工程管理：创建/查询/克隆/删除 RAN 规划工程，支持 LTE/NR 制式与多坐标系；分页改为 cursor，新增克隆与批量删除接口。

## 版本历史
| 版本 | 状态 | 生效日期 | 兼容期至 | 重大变更 |
|---|---|---|---|---|
| v2 | current | 2026-03-01 | — | 分页由 page/size 改为 cursor；字段 `proj_type` 重命名为 `radio_tech`；新增 `POST /projects/{id}/clone` 与 `POST /projects:batchDelete`；坐标系字段 `coord_sys` 由自由字符串收敛为枚举 EPSG 编码 |
| v1 | deprecated | 2025-06-01 | 2026-09-01 | 初版：page/size 分页，仅支持单工程增删查 |

## 下线计划
- v1：2026-09-01 停止服务。迁移要点：
  - 列表分页参数 `page`/`size` → `cursor`/`limit`，响应中的 `total`/`page` → `next_cursor`；
  - 请求/响应字段 `proj_type`（值 `lte`/`nr`）→ `radio_tech`（值 `LTE`/`NR`，大写）；
  - `coord_sys` 自由字符串（如 `"WGS84"`）→ EPSG 枚举（如 `"EPSG:4326"`）；
  - 批量删除从「循环单删」改用 `POST /projects:batchDelete`。
  - 破坏性变更记录见 ../../../decisions/0007-projects-api-v2.md（如适用）。
