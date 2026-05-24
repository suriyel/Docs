---
title: 规划成果提交与审批 概述
scenario: result-submission
tags: [domain, result-submission]
status: stable
owners: ['@ran-planning']
updated: 2026-05-24
---

# 规划成果提交与审批 概述

## 领域概念

- 提交单(Submission)：规划成果进入审批流的聚合根，一次提交对应一份成果包的一个版本。聚合了成果包引用、提交人、提交说明、状态、审批记录与基线快照。状态机：draft → submitted → under_review → approved/rejected → published，另有 withdrawn 撤回态。一份成果包同一时刻只允许一张活动提交单。
- 成果包(Result Package)：被提交的内容载体，是站点规划/覆盖规划/容量规划等场景产出的交付物集合（站表、工参表、覆盖/干扰图件、GIS 矢量等，详见 ../site-planning/deliverables.md）。提交单不复制成果内容，只引用成果包标识与内容哈希(content hash)，用哈希锁定"提交的到底是哪一版"。
- 审批(Review/Approval)：审批人依据角色与规则对提交单做出通过/驳回/转交决定的过程。承载审批意见、审批人、时间、附带条件，支持加签与会签。审批不修改成果内容，只改变提交单状态并产出审批记录(Review Record)。
- 基线(Baseline)：审批通过后对成果包内容做的只读冻结快照，带唯一基线版本号(如 v1.0)。基线一经冻结不可原地修改，是对外发布与回溯的唯一可信来源，与 ../../ipd/ 项目的 `status: baseline`、根目录 ../../VERSIONS.md 的版本行一一对应。
- 发布(Publish)：把已冻结基线对外可见、可被下游（网管开站、施工、归档复核）引用的动作。发布是审批通过后的独立步骤，允许"通过但暂不发布"。

## 主链路

规划完成（站点/覆盖/容量成果定稿）→ 发起提交（创建提交单 draft，绑定成果包与内容哈希，填写提交说明）→ 提交进入审批流（submitted）→ 审批人受理并评审（under_review，可加签/会签）→ 审批通过（approved，冻结基线并分配版本号）→ 发布为基线版本对外可用（published）。

关键分支：审批驳回（rejected）回退到 draft，规划人按审批意见修改后重新提交；提交人在进入终态前可撤回（withdraw）到 draft；审批超时触发升级或默认转交（详见 ./review-approval.md）；published 基线只读，需变更时另起新提交单生成更高版本号基线，旧基线保留可回溯。

## 本场景文档
- submission-workflow.md   提交流程与状态机
- review-approval.md   审批规则与驳回回退
- baseline-versioning.md   基线冻结与版本号
