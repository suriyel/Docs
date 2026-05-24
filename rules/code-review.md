---
title: 代码评审规范
tags: [rules, review]
status: draft
owners: ['@<负责小组>']
updated: <YYYY-MM-DD>
---

# 代码评审规范

> 一句话：评审的门槛、清单与流程。（填好后删除本引用块）

<!-- 填写说明：清单要可勾选；门槛要明确（几人 approve、CI 是否必过）。 -->

## 合并门槛
- 至少 <N> 人 approve
- CI <必须 / 不要求> 通过
- <其它前置：覆盖率、无未解决 comment……>

## 评审清单
- [ ] 符合 coding-style.md / naming.md
- [ ] 有对应测试（见 testing.md）
- [ ] 无安全问题（见 security.md）
- [ ] 接口 / 套路 / 决策已按 PR checklist 同步文档
- [ ] <其它>

## 流程
<!-- 谁发起、谁评审、如何处理分歧 -->
- <填写>
