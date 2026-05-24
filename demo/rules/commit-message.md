---
title: 提交信息规范
tags: [rules, git, commit]
status: stable
owners: ['@platform-arch']
updated: 2026-05-24
---

# 提交信息规范

统一的 commit message 格式，遵循 Conventional Commits。CI 用 commitlint 校验 squash 后的合并提交（见 git-workflow.md），不合规阻断合并。规范的提交信息是自动生成 CHANGELOG 与版本判定（见 ../VERSIONS.md）的输入。

## 格式

```
<type>(<scope>): <subject>

<body：为什么改、影响范围、关键取舍，可选>

<footer：关联 issue / BREAKING CHANGE，可选>
```

## type 清单

- `feat`：新增用户可感知功能（触发 minor 版本）。
- `fix`：修复缺陷（触发 patch 版本）。
- `perf`：性能优化（如栅格计算、空间查询提速），不改变行为。
- `refactor`：重构，无功能与行为变化。
- `docs`：文档与知识库（含本 `rules/`、`domain/`、`apis/` 等）。
- `test`：新增或修订测试，不改产品代码。
- `build`：构建、依赖、镜像、CMake/Gradle/pnpm 配置变更。
- `ci`：流水线与 CI 配置变更。
- `chore`：杂项（脚手架、版本号、不影响 src 的清理）。
- `revert`：回滚某次提交，body 注明被回滚的 commit hash。

## 约定

- subject：祈使句、中文为主（术语/标识符保留英文），首字母/首字不大写无要求，结尾**不加句号**，长度 ≤ 50 字符；描述「做了什么」而非「怎么做」。
- scope：取仓库模块名，受控枚举：`kernel`（C++ 内核）、`coverage`、`capacity`、`pci`、`neighbor`、`freq`、`site`（业务域）、`api`、`gis`（PostGIS/GDAL）、`ingest`（Kafka/Spark 数据接入）、`web`（前端）、`infra`、`docs`；跨多模块用 `*`，无明确模块可省略 scope。
- body：与 subject 间空一行；说明动机与影响，引用工参/地形数据格式变更、算法精度影响等关键背景；每行 ≤ 72 字符。
- footer：关联 issue 用 `Closes RAN-1234`；不兼容变更用 `BREAKING CHANGE: <说明>`（API/数据格式破坏，触发 major 版本，须同步 ../apis/ 与 ../VERSIONS.md）。

## 示例

```
feat(pci): 增加同频邻区 PCI mod3/mod30 冲突检测

规划新站点时，对一阶/二阶邻区做 mod3、mod30 冲突扫描，
冲突结果随覆盖预测一并下发前端高亮。复用既有邻区拓扑缓存，
单批 5000 小区检测耗时控制在 2s 内。

Closes RAN-2087
```
