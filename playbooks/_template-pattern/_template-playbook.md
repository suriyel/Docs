---
title: <套路名>
scenario: <pattern>
tags: [playbook]
status: draft
owners: ['@<负责小组>']
updated: <YYYY-MM-DD>
---

# <套路名>

> 一句话：这个套路解决什么重复任务。（填好后删除本引用块）

<!-- 填写说明：
     · 复制本目录为 <pattern>/，文件改名 <playbook>.md。
     · 套路 = 可照抄的步骤清单，步骤要具体到「在哪个文件改、改什么」。
     · 填写后删除所有 <!-- 指引 -->、<...> 占位与「例：」示例行。 -->

## 适用场景
<!-- 什么时候用 / 什么时候不要用这个套路。 -->
<...>
例：新增一个对内 REST 接口时用；改既有接口语义、或对外接口不适用。

## 步骤
<!-- 每步给出具体动作与落点；可勾选。 -->
1. [ ] <步骤一>
   例：在 `apis/internal/<api>/CHANGELOG.md` 确认/新建版本目录 v<n>/。
2. [ ] <步骤二>
   例：写 `v<n>/spec.openapi.yaml` 契约 + `v<n>/examples.md` 示例。
3. [ ] <步骤三>
   例：实现 controller/service，并在所在目录 README 登记。

## 检查清单
<!-- 完成判据，逐条可验证。 -->
- [ ] <完成判据>
  例：契约、示例、实现、README 登记齐全；`check_docs.py` 无 ERROR。
