---
title: 代码评审规范
tags: [rules, review]
status: stable
owners: ['@platform-arch']
updated: 2026-05-24
---

# 代码评审规范

评审的门槛、清单与流程。所有合入 `main` 的代码必经 PR 评审（见 git-workflow.md），评审既保证工程质量，也是领域知识（RAN 算法、地形数据语义）跨人沉淀的关键环节。

## 合并门槛

- 至少 **1 人** approve（普通变更）；触及计算内核 `kernel/`、覆盖/容量/PCI 算法、对外 API、数据格式或安全相关代码时，至少 **2 人** approve，其中一人须为对应模块 CODEOWNER。
- CI **必须**全绿：`make lint`、各语言测试、覆盖率门槛（见 testing.md）、安全扫描（见 security.md）、OpenAPI 契约校验（接口变更时）。任一红灯禁止合并。
- 所有 review comment 必须 resolved（修复或达成一致并记录结论），不得有未解决讨论。
- 变更若改动算法默认参数、传播模型系数、坐标系/投影或工参字段语义，须经 `@ran-algo` 复核并附验证数据（对比预测误差或回归测试结果）。

## 评审清单

- [ ] 符合 coding-style.md / naming.md（含物理量单位后缀），lint 已通过。
- [ ] 有对应测试且覆盖关键分支与边界（见 testing.md）；涉及算法的有数值/精度断言而非仅「不报错」。
- [ ] 无安全问题（见 security.md）：无硬编码凭据、外部输入已校验、地图/工参数据访问做了权限与脱敏。
- [ ] 接口 / 套路 / 决策已按 PR checklist 同步文档：API 改动更新 ../apis/ 的 OpenAPI 与示例，重要技术取舍补 ../decisions/ ADR，可复用模式补 ../playbooks/。
- [ ] 性能无明显回退：热点路径（栅格遍历、空间查询、Spark 作业）无新增 N+1 查询、无循环内堆分配、PostGIS 查询用上空间索引。
- [ ] 错误处理与可观测：异常不被吞掉，关键路径有结构化日志/指标，失败可定位。
- [ ] 向后兼容：DB schema、Kafka 消息格式、API 字段变更评估了兼容性，破坏性变更已标 `BREAKING CHANGE` 并同步 ../VERSIONS.md。

## 流程

- 发起：作者自审并跑完本地 `pre-commit` 与测试后开 PR，填写 PR 模板（变更说明、影响范围、测试方式、文档同步勾选项），关联 Jira（`RAN-xxxx`）。PR 应小而聚焦，建议 ≤ 400 行有效改动，超大改动先拆分或在描述中给出阅读顺序。
- 评审：评审人应在 1 个工作日内首次响应。意见按严重度标注：`[blocker]`（必须改）、`[suggest]`（建议）、`[nit]`（可选）、`[question]`（需澄清）。鼓励指出具体行并给出修改方向而非仅否定。
- 分歧处理：作者与评审人先在 PR 内对齐；无法达成一致时升级至模块 CODEOWNER 或 `@platform-arch` 裁决，结论沉淀为评论或 ADR。安全争议以 `@security` 意见为准。
- 合并：满足全部门槛后由作者执行 Squash and merge（见 git-workflow.md），合并标题符合 commit-message.md。
