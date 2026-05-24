---
title: 提交流程与状态机
scenario: result-submission
tags: [domain, result-submission]
status: stable
updated: 2026-05-24
---

# 提交流程与状态机

## 概念与规则

提交单(Submission)是规划成果进入审批流的载体。提交流程把"规划人手里的成果"转换为"经审批冻结、可对外发布的基线"，核心是一条带可逆分支的状态机。设计上遵循三条不变量：

- 单活动约束：一份成果包(Result Package)同一时刻最多有一张未到终态的提交单。新发起提交前，须确认该成果包没有处于 submitted/under_review/approved 的在途提交单，否则拒绝创建，避免同一成果出现两条并行审批线。
- 内容锁定：提交单创建时记录成果包标识与内容哈希(content hash)。提交进入审批流(submitted)后，成果内容只读；若规划人改动了成果，哈希与提交单不一致，提交单自动失效需重新发起，保证"审批的内容"与"提交时的内容"严格一致。
- 终态只进不退（基线侧）：一旦 published，成果被冻结为基线，不可原地回退；任何修改都走新提交单生成更高版本号的新基线（见 ./baseline-versioning.md）。

提交单关键字段：提交单号、成果包引用、内容哈希、提交人、提交说明（变更摘要、影响范围、关联 IPD 项目）、状态、审批链(approval chain)、当前处理人、审批记录列表、基线版本号（approved 后回填）、各状态时间戳。

## 状态与流转

状态集合：draft、submitted、under_review、approved、rejected、published、withdrawn。

- draft（草稿）：提交单已创建但未进入审批流。触发条件——规划人在成果定稿后发起提交，或被驳回(rejected)/撤回(withdrawn)后回到此态。可执行动作：编辑提交说明、重新绑定/刷新成果包哈希、提交(submit)、删除草稿。
- submitted（已提交）：进入审批流、等待受理。触发条件——draft 上执行 submit，且通过单活动约束与哈希校验。系统按审批规则解析出审批链与首个处理人并通知。可执行动作：审批人受理(开始评审)、提交人撤回(withdraw)。此态尚未有人开始评审。
- under_review（评审中）：至少一名审批人已受理。触发条件——审批人对 submitted 提交单执行受理(claim)。可执行动作：审批人通过(approve)、驳回(reject)、加签(add reviewer)、转交(reassign)；会签场景下需所有必签人完成后才推进；提交人仍可在最终决议前撤回(withdraw)。超时未决触发升级（见 ./review-approval.md）。
- approved（已通过）：审批链全部通过。触发条件——最后一名必签审批人 approve。系统立即冻结基线、分配基线版本号并回填提交单。可执行动作：发布(publish)。此态成果内容已冻结、只读，但尚未对下游可见。
- rejected（已驳回）：审批未通过。触发条件——任一具否决权审批人 reject。系统将提交单连同审批意见回退，提交人据意见修改成果后回到 draft 重新提交。
- published（已发布）：基线对外可见、可被下游引用。触发条件——approved 上执行 publish。终态，不可回退；需变更则另起新提交单。
- withdrawn（已撤回）：提交人主动撤回。触发条件——submitted/under_review 态下提交人执行 withdraw（approved/published 后不可撤回）。撤回后提交单回到 draft，已产生的审批意见保留为历史供参考。

流转一览：draft →(submit) submitted →(claim) under_review →(approve 全部通过) approved →(publish) published；under_review/任一审批环节 →(reject) rejected →(规划人修改) draft；submitted/under_review →(withdraw) withdrawn → draft。

## 边界与特例

- 撤回 vs 驳回：撤回由提交人主动发起、不含否定评价，常用于"自己发现要补数据"；驳回由审批人发起、附带不通过意见。两者都回到 draft，但审批记录里分别留痕 withdrawn/rejected，便于统计一次通过率。
- 通过但不发布：approved 与 published 拆为两步，支持"审批已过、等发布窗口或等关联项目同步发布"的场景；在 published 前基线已冻结但对下游不可见。
- 成果改动使提交失效：进入审批流后若检测到成果包内容哈希变化，提交单置为失效并通知提交人重新发起，防止"审批的是旧版、发布的是新版"。
- 跨场景成果：一份成果包可能横跨站点/覆盖/容量多个场景的交付物，提交时按成果包整体提交，审批链按成果涉及的专业域自动加入对应审批人（见 ./review-approval.md）。

## 相关
- 审批人/角色、驳回回退与超时处理见 ./review-approval.md
- approved 后基线冻结与版本号分配见 ./baseline-versioning.md
- 被提交的成果包构成见 ../site-planning/deliverables.md
- 提交单接口（提交/撤回/审批动作）规划沉淀于 ../../apis/internal/submissions/
- 关联 IPD 项目阶段见 ../../ipd/README.md
