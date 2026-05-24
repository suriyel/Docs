---
title: git 协作流程
tags: [rules, git]
status: stable
owners: ['@platform-arch']
updated: 2026-05-24
---

# git 协作流程

分支、合并、发布的统一流程。本仓库为单主线 + 短生命周期特性分支模型，所有变更经 Pull Request 合入。版本号与发布 tag 的语义约定以 ../VERSIONS.md 为权威来源，本文只描述操作流程，不重复版本规则。

## 分支模型

- 主线：`main`，单主线，始终可发布（绿色 CI）。禁止直接向 `main` 推送，受分支保护规则约束（必须 PR、必须通过状态检查、禁止 force-push）。
- 特性 / 修复分支：从最新 `main` 切出，命名见 naming.md（`feature/<jira-id>-<topic>` 等）。
- 单分支建议生命周期 ≤ 5 个工作日，避免长期分叉导致地形/算法模块大范围冲突；超过 3 天需每日 `git rebase main` 保持同步。
- release 分支：仅在打发布 tag 时按 ../VERSIONS.md 约定创建/复用，不用于日常开发。

## 提交

- 信息格式见 commit-message.md，CI 用 commitlint 校验，不合规阻断合并。
- 单个 PR 合并方式：**Squash and merge**，使 `main` 保持线性历史；合并后的 squash commit 标题即 PR 标题，须符合 commit-message.md。
- 特性分支内部可自由多次提交（含 WIP），无需逐条规范，最终由 squash 收敛为一条规范提交。
- 禁止在 PR 中混入无关重构与功能变更；C++ 内核、Java 服务、Python 算法、TS 前端跨层改动应尽量拆分为独立可评审的 PR。

## 合并

- 方式：PR + review，合并门槛（approve 人数、CI 必过、覆盖率）见 code-review.md。
- 前置条件（GitHub 状态检查，全部必过）：`make lint`（见 coding-style.md）、各语言单元/集成测试（见 testing.md）、安全扫描（见 security.md 的 SCA/SAST/secret scan）、OpenAPI 契约校验（接口变更时）。
- 分支落后于 `main` 时，必须先 rebase 或在 PR 内点「Update branch」重跑 CI 后方可合并；不接受基于过期基线的绿灯。
- 合并后自动删除源分支。

## 发布与回溯

- 发布：在 `main` 选定提交打 tag（`release-vN.n`），触发发布流水线构建 C++ 内核镜像、Java 服务镜像、前端产物；tag 与版本语义详见 ../VERSIONS.md。
- 回溯：按 ../VERSIONS.md 通过 `git checkout release-vN.n` 复现历史版本。
- Hotfix：从对应 `release-vN.n` tag 切 `hotfix/<jira-id>-<topic>` 分支修复，验证后打 `release-vN.n.1`，并将该修复 cherry-pick / 反向合并回 `main`，确保问题不在后续版本回归。
