---
title: git 协作流程
tags: [rules, git]
status: draft
owners: ['@<负责小组>']
updated: <YYYY-MM-DD>
---

# git 协作流程

> 一句话：分支、合并、发布的统一流程。（填好后删除本引用块）

<!-- 填写说明：与 ../VERSIONS.md 的版本约定保持一致，不要重复，互相引用即可。 -->

## 分支模型
- 主线：<例 main，单主线>
- 特性 / 修复分支：<命名见 naming.md>

## 提交
- 信息格式见 commit-message.md
- <是否要求 squash / 线性历史>

## 合并
- 方式：<PR + review，门槛见 code-review.md>
- <CI 必须通过等前置条件>

## 发布与回溯
- 发布打 tag、回溯 checkout：详见 ../VERSIONS.md
- Hotfix：<切 release-vN.n 改 → 打 release-vN.n.1>
