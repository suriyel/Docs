---
title: 基线冻结与版本号
scenario: result-submission
tags: [domain, result-submission]
status: stable
updated: 2026-05-24
---

# 基线冻结与版本号

## 概念与规则

基线(Baseline)是提交单(Submission)审批通过(approved)瞬间对成果包(Result Package)内容做的只读冻结快照。冻结的意义有三：锁定"这一版成果到底是什么"，使后续发布、引用、回溯都指向同一不可变内容；为成果分配全局唯一版本号，建立"版本 ↔ 内容 ↔ 责任人"的可信映射；与平台的版本治理体系（IPD 项目状态、根目录版本表、API 版本）对齐。

基线冻结时机与动作：审批链最后一名必签人 approve 的同一事务内，系统对成果包当前内容哈希(content hash)做快照、分配基线版本号、回填提交单、记录冻结时间与责任人，并把审批记录一并归档进基线。冻结后成果包内容只读；规划人要继续演进，须基于基线另起新提交单，通过后生成更高版本号的新基线，旧基线保留可回溯。

版本号规则：采用 `vN.n`（主.次）。主版本号(N)用于不兼容/重大方案变更（如规划区重划、传播模型大版本切换导致成果口径变化）；次版本号(n)用于增量修订（补站、局部工参调整、图件刷新）。版本号在基线冻结时分配，单调递增、不复用，撤回(withdrawn)与驳回(rejected)的提交单不占用版本号——只有真正冻结的基线才消耗号段。

## 状态与流转

基线状态随发布与演进推进：

- frozen（已冻结）：approved 后即冻结，内容只读，但尚未对下游可见，对应提交单 approved 态。
- published（已发布）：执行 publish 后基线对外可见、可被下游引用，对应提交单 published 态；同时在版本治理三处登记（见下）。
- superseded（被取代）：更高版本号基线发布后，旧基线自动标记 superseded，仍可读、可回溯，但不再是"当前生效"版本；下游默认引用当前生效基线。

发布同时完成三处版本登记，保证文档库内版本视图一致：

- IPD 项目：基线对应 IPD 项目从在研转为发布，项目 README frontmatter 置 `status: baseline`（参见 ../../ipd/README.md 中 active → baseline 的约定，以及 ../../ipd/projects/2024Q4-site-planning-v1.0/ 的 `status: baseline` 范例）。
- 根目录版本表：在 ../../VERSIONS.md 增一行，记录 `vN.n`、git tag `release-vN.n`、发布日期、对应 IPD 项目与状态 released；回溯历史靠 `git checkout release-vN.n`。
- API 版本：成果发布若伴随对外接口变更，按 ../../VERSIONS.md 的约定新建下一版接口目录（如 ../../apis/internal/sites/v2/）并更新该 API 的 CHANGELOG，参见 ../../apis/internal/sites/CHANGELOG.md 的版本历史/兼容期/下线计划写法。注意：成果基线版本号与 API 版本号是两套独立号段——基线管成果内容，API 版本管接口契约，二者通过 VERSIONS.md 关联但不强绑同号。

## 边界与特例

- 基线版本号 ≠ API 版本号 ≠ git tag：基线 `vN.n` 标识成果内容；API `vN` 标识接口契约；git tag `release-vN.n` 标识仓库快照。三者经 ../../VERSIONS.md 串联，不可混用。一次发布通常同时落 VERSIONS.md 行 + IPD `status: baseline` + 必要时新 API 版本。
- 撤回/驳回不占号：仅 approved 冻结才分配版本号，避免版本号因返工出现"空洞"或回退。
- Hotfix 已发布基线：published 基线只读，紧急修正按 ../../VERSIONS.md 约定切 `release-vN.n` 分支修改并打新 tag `release-vN.n.1`，对应另起一张提交单走简化审批后冻结为修订基线，旧基线置 superseded。
- 内容哈希一致性：冻结快照绑定提交时的内容哈希；若发布前发现成果与哈希不符（成果被旁路改动），拒绝发布并要求重新提交，确保发布内容与审批内容同一。
- 与成果交付的衔接：站点规划交付物自身有 draft → released → archived 的生命周期（见 ../site-planning/deliverables.md）。本场景的基线冻结发生在交付物 released 之后、对外发布之前，是把"专业内定稿的交付物"升格为"经审批冻结、平台级可信发布的基线"的环节，两套状态各管一段，不重复。

## 相关
- approved 触发冻结的状态机见 ./submission-workflow.md
- 触发冻结的审批通过条件见 ./review-approval.md
- 版本 ↔ git tag ↔ IPD 项目映射见 ../../VERSIONS.md
- IPD 项目 active/baseline 约定见 ../../ipd/README.md
- API 版本与兼容期写法参考 ../../apis/internal/sites/CHANGELOG.md
