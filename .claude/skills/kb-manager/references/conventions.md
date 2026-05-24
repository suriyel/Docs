# 知识库管理 约定参考

> 本库的全部硬约定。增删改查拿不准时查这里。
> 目录：1. 四层结构与字数 · 2. 目录地图 · 3. frontmatter schema · 4. 命名约定 · 5. status 生命周期 · 6. 登记契约 · 7. 范围边界

## 1. 四层结构与字数约束
| 层 | 文件 | 作用 | 上限 |
|---|---|---|---|
| 1 | `README.md` | 地图：有什么 | ≤ 50 行 |
| 2 | `INDEX.md` | 任务路由：做 X 读哪几篇 | ≤ 200 行 |
| 3 | `<dir>/README.md` | 目录清单：本目录有哪些文件 | ≤ 30 行 |
| 4 | 具体文档 | 真正的知识 | ~2000 字，超 ~3000 必拆 |

原则：每层不重复下层内容；下钻一次，信息密度加深一次。

## 2. 目录地图（放哪 / 用哪个模板 / 就地填还是复制 / 命名）
| 文档类型 | 目录 | 模板 | 就地填 / 复制 | 命名 |
|---|---|---|---|---|
| 规则规范 | `rules/` | 既有 7 篇 | 就地填；新增则仿写 | `<topic>.md`（kebab） |
| 业务领域 | `domain/<scenario>/` | `domain/_template-scenario/` | 复制目录 | 场景 kebab；入口 `overview.md` |
| 算法 | `algorithms/<scenario>/` | `algorithms/_template-scenario/` | 复制目录 | 同上 |
| 套路 playbook | `playbooks/<pattern>/` | `playbooks/_template-pattern/` | 复制目录 | 套路 kebab |
| 自有接口 | `apis/internal/<api>/v<n>/` | `apis/internal/_template-api/` | 复制目录 | api kebab；版本目录 `v1/ v2/` |
| 三方接口 | `apis/external/<vendor>/` | `apis/external/_template-vendor/` | 复制目录 | vendor kebab |
| 技术决策 ADR | `decisions/` | `decisions/template.md` | 复制为新编号 | `NNNN-<short-title>.md` |
| 架构-三方件 | `architecture/third-party-usage/` | `_template-lib.md` | 复制 | `<lib>.md` |
| 架构-约束 | `architecture/constraints/` | `_template-constraint.md` | 复制 | `<constraint>.md` |
| 工程经验 | `engineering/<area>/` | `engineering/_template-topic.md` | 复制 | `<topic>.md` |
| IPD 项目 | `ipd/projects/<proj>/` | `ipd/projects/_template/` | 复制**整目录** | `<YYYYQn>-<topic>-v<N>.<n>/` |

顶层 meta 文件（一般不新增、不当普通文档处理）：`README.md INDEX.md MANIFEST.yaml VERSIONS.md AGENTS.md pull-request-template.md docs-knowledge-plan.md`。

## 3. frontmatter schema
```yaml
---
title: <标题>                      # 必填
phase: plan | develop | verify     # 仅 ipd/ 下
project: <YYYYQn-topic-vN.n>       # 仅 ipd/ 下
scenario: <场景>                   # domain / algorithms / playbooks 填
tags: [<tag1>, <tag2>]
status: draft | stable | baseline | deprecated
since: v2.0                        # 仅需标版本差异时
deprecated_in: v3.0                # 仅需标版本差异时
superseded_by: <相对路径>          # 仅 deprecated 时
owners: ['@<负责小组>']
updated: <YYYY-MM-DD>              # 改动即更新为今天
related:
  - <相对路径>
---
```
**省略原则**：能不填的字段删掉，避免 frontmatter 比正文长。
各区常用字段：rules → title/tags/status/owners/updated；domain·algorithms·playbooks → 再加 `scenario`；ipd → 再加 `phase`/`project`；仅废弃时加 `superseded_by`。

## 4. 命名约定
- 文件 / 目录一律 kebab-case 小写。
- ADR：`NNNN-<short-title>.md`，`NNNN` 四位、看 `decisions/` 现有最大号 +1。
- IPD 项目目录：`<YYYYQn>-<topic>-v<N>.<n>`，如 `2025Q1-payment-v2.0`。
- API 版本目录物理并存：`v1/ v2/ ...`，新版本新建目录，不覆盖旧版。
- `_template*` 与 `decisions/template.md` 是只读骨架：复制后改名使用，绝不就地当成品改。

## 5. status 生命周期
`draft`（在写）→ `stable`（稳定）→ `baseline`（随项目发布冻结——属发布动作，本技能不主动置）。
过时但保留：`deprecated` + `superseded_by: <相对路径>`。

## 6. 登记契约（最重要）
- 每篇第四层文档都要能从导航链被找到：**至少**出现在所在目录的 `README.md` 清单里。
- 值得作为任务入口的，加进 `INDEX.md` 对应任务段。
- `MANIFEST.yaml` 由 `scripts/gen_manifest.py` 自动生成，**勿手改**。
- orphan（任何 README / INDEX 都不引用的内容文档）= 缺陷，收尾用 `check_docs.py` 检出。

## 7. 范围边界
本库版本交给 git：除 API 外走单主线，发布时打 tag `release-vN.n`，回溯靠 `git checkout`。
**本技能不做**：git 操作、打 tag、改 `VERSIONS.md` 发布行、`status: baseline` 冻结。这些由人工在发布时执行；技能可在汇报里**提示**用户去做。
