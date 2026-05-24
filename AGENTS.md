# AGENTS.md

> 【模板·参考】本文件应放在**仓库根目录**（与 `docs/` 同级），供代码 agent 首读。
> 当前置于 docs 根仅作示例，落地时移动或复制到仓库根。

## 给 agent 的唯一约定
处理任何任务前，**先读 `docs/INDEX.md`**，按任务路由到对应文档；**不要扫描全目录**。

- 找规范 → `docs/rules/`
- 找接口 → `docs/apis/`（先看对应 `CHANGELOG.md` 确认版本）
- 找套路 → `docs/playbooks/`
- 问「为什么这么设计」 → `docs/decisions/`
- 理解业务 / 算法 → `docs/domain/`、`docs/algorithms/`

提交前对照 `docs/rules/` 与 PR checklist（见 `docs/pull-request-template.md`）。
