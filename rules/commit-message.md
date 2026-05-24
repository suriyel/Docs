---
title: 提交信息规范
tags: [rules, git, commit]
status: draft
owners: ['@<负责小组>']
updated: <YYYY-MM-DD>
---

# 提交信息规范

> 一句话：统一的 commit message 格式。（填好后删除本引用块）

<!-- 填写说明：给出格式模板 + type 清单 + 至少一个完整示例。 -->

## 格式
```
<type>(<scope>): <subject>

<body：为什么改，可选>

<footer：关联 issue / BREAKING CHANGE，可选>
```

## type 清单
- feat / fix / docs / refactor / test / chore / <按需增删>

## 约定
- subject <时态、长度、是否句号等约定>
- scope <模块名取值范围>

## 示例
```
feat(payment): 增加幂等键校验

调用方重试时避免重复扣款。
Closes #123
```
