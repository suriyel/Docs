---
title: 新增 RESTful 接口
scenario: add-api
tags: [api, playbook]
status: draft
owners: ['@<负责小组>']
updated: <YYYY-MM-DD>
---

# 新增 RESTful 接口

> 一句话：从零新增一个 RESTful 接口的标准步骤。（填好后删除本引用块）

<!-- 填写说明：套路 = 可照抄的步骤清单。把项目里真实步骤 / 路径补全。 -->

## 适用场景
新增一个对内 RESTful 接口时。

## 步骤
1. [ ] 设计契约：在 ../../apis/internal/<api>/v<n>/ 写 spec.openapi.yaml
2. [ ] 注册路由 / 控制器：<位置与方式>
3. [ ] 实现 + 入参校验（见 ../../rules/security.md）
4. [ ] 写示例：examples.md
5. [ ] 补测试（见 ../../rules/testing.md）
6. [ ] 更新 <api>/CHANGELOG.md
7. [ ] 按 PR checklist 自检

## 检查清单
- [ ] 契约、实现、示例、测试、CHANGELOG 五者一致
