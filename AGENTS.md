# AGENTS.md

> 【模板·参考】放在**仓库根目录**（与 `docs/` 同级），代码 agent 首读。当前置于 docs 根仅作示例，落地时移动 / 复制到仓库根。
> `<...>` 为占位符，按实际项目替换；末节「Docs 使用引导」保持不变。
> 原则：只写「删了 agent 会出错」的信息；详情用 `docs/...` 路径**按需引用**（不内联），保持懒路由。

## 1. 项目概述
<一段话：项目定位 + 技术栈>。
例：无线网规(RAN)平台——为运营商做站点规划、覆盖预测与频率优化。后端 Spring Boot (Java 17)，前端 React + TypeScript，分布式计算 Spark，空间数据 PostGIS、缓存 Redis、消息 Kafka。

## 2. 目录结构
仅列顶层与非显然项；细粒度结构 agent 读码自取。
```
<repo>/
├── backend/     # Spring Boot 服务：站点 / 覆盖预测 / 项目管理
├── frontend/    # React + TS 前端
├── compute/     # Spark 作业：传播模型、覆盖栅格计算
├── docs/        # ⭐ 知识库——任何任务先查（见文末「Docs 使用引导」）
└── <...>
```

## 3. 快速命令
只列猜不出的非标准命令；标准 `mvn test` / `npm test` 不赘述。
| 用途 | 命令 |
|---|---|
| 构建（全栈） | `<...>` |
| 启动后端 | `<...>` |
| 启动前端 | `<...>` |
| 格式化 | `<...>`（规范见 `docs/rules/coding-style.md`） |
| 质量检查 / lint | `<...>` |
| 环境配置 | `<...>`（必需环境变量见 `<...>`） |

## 4. 架构
<2–4 句：前后端边界、关键数据流、核心依赖与其角色>。
为什么这么设计 → `docs/decisions/`；跨模块约束与三方件用法 → `docs/architecture/`。

## 5. 关键约束
不可违反的规范以 `docs/rules/` 为准，本节只点最易踩的几条：
- 代码风格 → `docs/rules/coding-style.md`
- 命名（含单位后缀，如 `freq_mhz` / `rsrp_dbm` / `azimuth_deg`）→ `docs/rules/naming.md`
- 层级依赖：<一句话，如 controller → service → repository 单向，禁反向 / 跨层>
- 安全：禁硬编码凭证、禁 SQL 拼接、输入必校验 → `docs/rules/security.md`
- 提交 / 分支 / PR → `docs/rules/git-workflow.md`、`docs/rules/commit-message.md`、`docs/rules/code-review.md`
- 测试（金字塔、覆盖率门槛）→ `docs/rules/testing.md`

## Docs 使用引导（勿删）
`docs/` 是「四层渐进式披露」知识库，价值在导航契约，不在文件本身。

**查找**：处理任何任务前，**先读 `docs/INDEX.md`** 按任务路由到对应文档，**不要扫描全目录**。
- 找规范 → `docs/rules/`
- 找接口 → `docs/apis/`（先看对应 `CHANGELOG.md` 确认版本）
- 找套路 → `docs/playbooks/`
- 问「为什么这么设计」 → `docs/decisions/`
- 理解业务 / 算法 → `docs/domain/`、`docs/algorithms/`

**增删改**：要往 `docs/` 加文档、改文档、废弃 / 删文档，或问「这个记在哪」，**一律用 `kb-manager` skill**——它每次操作都同步 `README` / `INDEX` / `MANIFEST` 并守住 frontmatter 与行 / 字数约束。**直接 `Write` 文件会破坏导航契约，让文档没人找得到。**（skill 不碰 git / tag / 发布冻结，那些人工做。）

提交前对照 `docs/rules/` 与 PR checklist（见 `docs/pull-request-template.md`）。
