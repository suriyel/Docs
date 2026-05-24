# 代码库领域知识 docs/ 规划方案

## 一、设计原则

1. **版本交给 git**：除 API 外，所有内容走单主线，发布时打 git tag `release-vN.0`；需要回溯时 `git checkout`。少数版本差异用 frontmatter 的 `since` / `deprecated_in` 标。
2. **API 例外**：因前后版本可能同时被调用，`apis/<api>/v1/`、`v2/` 物理并存。
3. **IPD 按项目归档**：每个项目一个目录（名字带版本号），不在 `ipd/v2.0/` 嵌套。
4. **渐进式披露（agent 友好的核心）**：四层结构，逐层下钻，每层有字数硬约束。
5. **原子化**：单文件聚焦单主题，~2000 字内。
6. **索引化 + 元数据化**：`README.md` 是地图，`INDEX.md` 是路由表，`MANIFEST.yaml` 是机器索引，frontmatter 标 tag/状态/关联。

---

## 二、检索四层结构

```
第一层  docs/README.md          地图          ≤ 50 行     "有什么"
第二层  docs/INDEX.md           任务路由表     ≤ 200 行    "做 X 该读哪几篇"
第三层  docs/<dir>/README.md    目录清单       ≤ 30 行     "本目录有哪些文件"
第四层  具体文档                 内容           ~ 2000 字   真正的知识
可选    docs/MANIFEST.yaml      机器索引       —          agent 一次性加载
```

**核心约束**：每层不重复下层内容；下钻一次，信息密度加深一次。

---

## 三、目录结构

```
docs/
├── README.md                  # 第一层：地图（≤ 50 行）
├── INDEX.md                   # 第二层：任务→路径路由表
├── MANIFEST.yaml              # 可选：机器可读全量索引
├── VERSIONS.md                # 版本 ↔ git tag 映射表
│
├── rules/                     # 不可违反的规范（git 增量）
│   ├── README.md              # 第三层：文件清单
│   └── *.md
│
├── ipd/                       # IPD 流程产物（按项目归档）
│   ├── README.md              # 项目清单 + 当前活动项目
│   └── projects/
│       ├── 2024Q1-initial-v1.0/         # 已发布（status: baseline）
│       │   ├── plan/                    # prd / sdd / test-strategy
│       │   ├── develop/                 # ar/ + api-spec/
│       │   └── verify/                  # system / performance / reliability
│       ├── 2025Q1-payment-v2.0/         # 已发布
│       └── 2025Q4-data-platform-v3.0/   # 当前在研（active）
│
├── apis/                      # 接口契约（按 API 版本物理并存）
│   ├── README.md
│   ├── internal/
│   │   └── <api-name>/
│   │       ├── CHANGELOG.md   # 版本演进 + 兼容期 + 下线计划
│   │       ├── v1/            # 兼容期（spec + examples）
│   │       └── v2/            # 当前生效
│   └── external/
│       └── <vendor>/          # usage.md + examples.md + CHANGELOG.md
│
├── architecture/              # 软件架构（git 增量）
│   ├── README.md
│   ├── third-party-usage/     # 三方件封装与使用约束
│   └── constraints/           # 架构设计约束
│
├── decisions/                 # ADR（时间线，git tag 标版本对应关系）
│   ├── README.md
│   ├── template.md
│   └── NNNN-*.md
│
├── domain/                    # 领域知识（按场景，git 增量）
│   ├── README.md
│   └── <scenario>/
│
├── algorithms/                # 算法（按场景，git 增量）
│   ├── README.md
│   └── <scenario>/
│
├── playbooks/                 # 重复性固定套路（git 增量）
│   ├── README.md
│   ├── config-adaptation/
│   ├── add-api/
│   └── <pattern>/
│
└── engineering/               # 工程经验（git 增量）
    ├── README.md
    └── build-deploy/
```

> **`ipd/projects/<...>/develop/api-spec/` vs `apis/`**：前者是项目期接口规格，后者是当前生效契约。项目验收后接口稳定，沉淀进 `apis/<api>/vN/`。

---

## 四、四层模板

### 4.1 第一层 `docs/README.md`（≤ 50 行）

```markdown
# 文档库

## 入口
- 任务找文档 → INDEX.md
- 版本/发布 → VERSIONS.md
- 全量索引（agent） → MANIFEST.yaml

## 目录速览
| 目录 | 内容 | 何时来 |
|---|---|---|
| rules/         | 不可违反的规范        | 写代码/评审前 |
| ipd/           | 项目档案（PRD/设计/测试） | 启动项目、复盘 |
| apis/          | 接口契约 + 示例       | 调用/提供接口 |
| architecture/  | 三方件、架构约束      | 涉及三方件/跨模块 |
| decisions/     | 技术决策 ADR          | 重构、质疑现状 |
| domain/        | 业务领域知识          | 理解业务 |
| algorithms/    | 算法文档              | 实现算法 |
| playbooks/     | 重复任务套路          | 套路化任务 |
| engineering/   | 构建/部署/调试经验    | 工程问题 |

## 给 agent 的提示
开始任何任务前：先读 INDEX.md 找入口，不要扫描全目录。
```

### 4.2 第二层 `docs/INDEX.md`（任务路由表）

```markdown
# 任务索引

## 实现新功能
1. ipd/projects/<current>/plan/prd.md      # 需求
2. ipd/projects/<current>/plan/sdd.md      # 总体设计
3. domain/<scenario>/                       # 业务语义
4. apis/internal/<related>/v<n>/            # 相关接口
5. playbooks/                               # 命中套路则用
6. rules/                                   # 提交前对照

## 修 bug
1. engineering/build-deploy/                # 若构建/部署相关
2. architecture/third-party-usage/<lib>.md  # 若三方件相关
3. decisions/                               # 理解"为什么这么写"

## 调用接口
1. apis/internal/<api>/CHANGELOG.md         # 先确认版本
2. apis/internal/<api>/v<n>/

## 新增接口
playbooks/add-api/

## 升级接口（v2 → v3）
1. apis/internal/<api>/v2/                  # 现状
2. 新建 apis/internal/<api>/v3/
3. 更新 apis/internal/<api>/CHANGELOG.md
4. 重大变更 → decisions/NNNN-*.md

## 接入新三方件
1. architecture/third-party-usage/README.md # 已有范式
2. 新建 architecture/third-party-usage/<lib>.md
3. 重大选型 → decisions/

## 写测试报告
1. ipd/projects/<current>/plan/test-strategy.md
2. 历史参考 ipd/projects/<相似项目>/verify/
3. 产出 ipd/projects/<current>/verify/

## 启动新项目
1. ipd/projects/                            # 看类似项目作模板
2. 新建 ipd/projects/<YYYYQn>-<topic>-v<N>.<n>/

## 回溯历史版本
1. VERSIONS.md 查 git tag
2. git checkout release-v<N>.<n>

## 项目基线冻结（发布）
1. ipd/projects/<project>/ frontmatter status → baseline
2. VERSIONS.md 标 released
3. git tag release-v<N>.<n>
```

### 4.3 第三层 子目录 `README.md`（≤ 30 行）

```markdown
# rules/

不可违反的规范。

- coding-style.md      编码风格
- naming.md            命名规范
- git-workflow.md      git 协作
- commit-message.md    提交信息
- code-review.md       代码评审
- testing.md           测试规范
- security.md          安全规范
```

### 4.4 可选 `MANIFEST.yaml`（agent 一次加载）

```yaml
version: 1
generated_at: 2025-11-12
files:
  - path: domain/checkout/overview.md
    title: 结账流程概述
    tags: [checkout, payment, domain]
    status: stable
    summary: 描述结账主链路的领域模型与状态机
  - path: playbooks/add-api/restful.md
    title: 新增 RESTful 接口
    tags: [api, playbook]
    status: stable
    summary: 从注册路由到补测试的完整套路
```

可由脚本从各文档 frontmatter 自动生成，避免人工维护。

---

## 五、frontmatter 字段（精简）

```yaml
---
title: 支付模块 AR
phase: develop                    # plan | develop | verify | null
project: 2025Q1-payment-v2.0      # 仅 ipd/ 下文档
scenario: checkout                # domain / algorithms / playbooks 填
tags: [payment, idempotency]
status: draft | stable | baseline | deprecated
since: v2.0                       # 仅需标注版本差异时用
deprecated_in: v3.0               # 仅需标注版本差异时用
superseded_by: <相对路径>         # 仅 deprecated 时用
owners: ['@支付组']
updated: 2025-11-12
related:
  - apis/internal/payment/v2/spec.openapi.yaml
  - decisions/0002-event-driven-payment.md
---
```

**省略原则**：能不填的字段不填，避免 frontmatter 比正文还长。

---

## 六、版本管理操作约定

| 行为 | 操作 |
|---|---|
| 平常演进 | 直接改文档，正常 commit |
| 发布版本 | `git tag release-vN.n` + 更新 `VERSIONS.md` + IPD 项目 `status: baseline` |
| 回溯历史 | `git checkout release-vN.n` 或 GitHub 切 tag 浏览 |
| 文档过时但保留 | 置 `status: deprecated`，加 `superseded_by` |
| API 出新版本 | 新建 `apis/<api>/v<n+1>/`，更新 `CHANGELOG.md` |
| Hotfix 已发布版本 | 切 `release-vN.n` 分支改，改完打新 tag `release-vN.n.1` |
| 文档大幅重写 | 直接改，靠 git history 看历史；如需明确替代关系，旧文置 deprecated |

---

## 七、典型场景 → agent 阅读路径

> 入口都是 `INDEX.md` 而非各目录乱翻。

| 场景 | 路径（简略） |
|---|---|
| 实现新功能 | INDEX → ipd/projects/\<current\>/plan → domain → apis → playbooks → rules |
| 修 bug | INDEX → engineering 或 architecture/third-party-usage → decisions |
| 新增接口 | INDEX → playbooks/add-api → apis/internal/\<existing\>/ |
| 调用接口 | INDEX → apis/internal/\<api\>/CHANGELOG → \<api\>/v\<n\>/ |
| 接入三方件 | INDEX → architecture/third-party-usage → 新建 + 必要时 decisions |
| 回溯历史版本 | INDEX → VERSIONS.md → git checkout tag |
| 启动新项目 | INDEX → ipd/projects/（看模板）→ 新建项目目录 |
| 项目基线冻结 | INDEX → 切 status + VERSIONS.md + git tag |

---

## 八、agent 协作关键建议

1. **`INDEX.md` 是 agent 唯一固定入口**：所有任务先读它，禁止扫描全目录。
2. **每层 README 严控字数**：顶层 ≤ 50 行、子目录 ≤ 30 行；超了就拆。
3. **`MANIFEST.yaml` 由脚本生成**：从各文档 frontmatter 抽取，CI 中校验。
4. **`playbooks/` 优先建设**：盘点最高频 3~5 个套路写出，立刻见效。
5. **仓库根 `AGENTS.md`**：一句话告诉 agent「先读 `docs/INDEX.md`」。
6. **PR 模板 checklist**：是否同步 `apis/` / `playbooks/` / `decisions/` / `INDEX.md`。
7. **避免长文档**：单文件超 ~3000 字就拆。

---

## 九、落地步骤

1. 建空骨架 + 四层模板（顶层 README / INDEX / VERSIONS / 子目录 README）。
2. 当前在研项目按 `ipd/projects/<YYYYQn>-<topic>-v<N>.n>/` 迁入。
3. 历史已发布版本，按项目目录归档 + `status: baseline` + 打 git tag 补回。
4. **优先填 `playbooks/`**：3~5 个高频套路先写。
5. 已有三方件封装规范迁入 `architecture/third-party-usage/`。
6. 追溯补 3~5 条重大 ADR。
7. 加脚本：从 frontmatter 生成 `MANIFEST.yaml`；CI 校验 README 行数、字段完整性。
8. PR 模板加 checklist。
