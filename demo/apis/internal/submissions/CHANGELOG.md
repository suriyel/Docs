# submissions API CHANGELOG

> 版本演进 + 兼容期 + 下线计划。调用方先读这里，确认该用哪个版本。

## 当前生效
- v2 — 规划成果提交单管理：基于规划工程创建提交单，进入审批流（审批/驳回/撤回），通过后冻结基线并发布版本号。状态枚举改为英文（DRAFT/SUBMITTED/UNDER_REVIEW/APPROVED/REJECTED/PUBLISHED/WITHDRAWN）；分页改为 cursor；审批/驳回拆分为独立端点并新增批量审批。

## 版本历史
| 版本 | 状态 | 生效日期 | 兼容期至 | 重大变更 |
|---|---|---|---|---|
| v2 | current | 2026-03-01 | — | 状态由中文枚举（待审批/审批中/已通过/已驳回/已撤回）改为英文枚举并细化为 7 态（新增 DRAFT/PUBLISHED）；分页由 `page/size` 改为 `cursor/limit`，响应 `total`/`page` → `next_cursor`；审批动作由单一 `POST /submissions/{id}/review`（带 `action=approve\|reject`）拆分为 `POST .../approve` 与 `POST .../reject`；新增 `POST .../withdraw` 撤回与 `POST /submissions:batchApprove` 批量审批；通过后返回 `published_version` 冻结基线 |
| v1 | deprecated | 2025-09-01 | 2026-12-01 | 初版：page/size 分页，中文状态枚举，审批/驳回合并于单一 review 端点，无撤回与批量审批，无基线版本号 |

## 下线计划
- v1：2026-12-01 停止服务。迁移要点：
  - 状态枚举中文 → 英文：`待审批`→`SUBMITTED`、`审批中`→`UNDER_REVIEW`、`已通过`→`APPROVED`（基线发布后为 `PUBLISHED`）、`已驳回`→`REJECTED`、`已撤回`→`WITHDRAWN`；v2 另新增草稿态 `DRAFT`；
  - 列表分页参数 `page`/`size` → `cursor`/`limit`，响应中的 `total`/`page` → `next_cursor`；
  - 审批由 `POST /submissions/{id}/review`（`{"action":"approve\|reject","comment":"..."}`）改为两个独立端点 `POST /submissions/{id}/approve` 与 `POST /submissions/{id}/reject`；
  - 撤回由「驳回到草稿」改用语义明确的 `POST /submissions/{id}/withdraw`（仅提交人可调用）；
  - 批量审批从「循环单审」改用 `POST /submissions:batchApprove`；
  - 通过后需读取新增字段 `published_version` 以引用冻结基线。
  - 破坏性变更记录见 ../../../decisions/0009-submissions-api-v2.md（如适用）。
