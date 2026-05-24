---
name: kb-manager
description: "对采用「四层渐进式披露」结构的 docs 知识库做规范化增删改查：新增/记录/编写文档、修改/更新/废弃文档、查找某内容记在哪、删除文档、记录 ADR、新增接口(API)/套路(playbook)/领域(domain)/规则(rules)/算法文档、从模板启动 IPD 项目。只要用户想往文档库里加东西、改文档、问『这个写在哪』、或删文档，就务必使用本技能——即便只说『加个文档』『更新下那篇』『这个记哪』『删掉它』也要用。核心价值是每次操作都同步 README/INDEX/MANIFEST 并保持 frontmatter 与行/字数约束合规；直接写文件会破坏导航契约，让文档没人找得到。"
---

# 知识库管理 —— 知识库的增删改查与索引同步

本技能在采用「四层渐进式披露」结构的 docs 知识库上做 CRUD。这套库的价值不在文件本身，而在**导航契约**：第一层 `README.md`（地图）→ 第二层 `INDEX.md`（任务路由）→ 第三层各目录 `README.md`（清单）→ 第四层具体文档。agent 靠这条链逐层下钻找知识。

直接 `Write` 一个文件看似完成了，却会让新文档**没被任何目录 README 列出、没进 INDEX 路由、没进 MANIFEST**——于是谁也找不到它，契约被悄悄破坏。本技能的职责就是：**每次增删改都让导航层与内容保持一致**，并守住 frontmatter 与字数约束。

**开始时宣告：** "我在用 知识库管理 skill —— 在保持索引同步的前提下完成文档操作。"

**范围边界**：本技能只管文件级 CRUD 与索引同步。**不碰 git、不打 tag、不改 `VERSIONS.md` 的发布行、不做 `status: baseline` 冻结**——发布与版本生命周期留给人工。（接口出新版本时「建 v 目录 + 写 CHANGELOG」属于文档创建，包含在内；但 `VERSIONS.md` 与 tag 不动。）

## 核心原则
1. **导航契约高于一切**：任何新增/移动/删除文档，必须同步它所在目录的 `README.md` 清单、必要时 `INDEX.md` 路由、以及 `MANIFEST.yaml`。orphan（任何索引都不引用的文档）= 缺陷。
2. **原子化 + 字数约束**：单文档聚焦单主题（~2000 字，超 ~3000 必拆）；顶层 `README` ≤50 行、子目录 `README` ≤30 行、`INDEX` ≤200 行；超了就精简或拆。
3. **frontmatter 合规**：按 schema 维护，遵循「能不填就删」。改动文档时顺手把 `updated` 改成今天。
4. **就地填 vs 复制**：`rules/`、`decisions/0001-…`、`engineering/build-deploy/overview.md` 等是「就地填充」的真实文档；`_template-*`、`_template/`、`decisions/template.md` 是只读骨架，**只能复制成新文件、绝不就地当成品改**。

## 前置：定位根并先读 INDEX
1. **定位文档根**：含 `INDEX.md` + `README.md`（且有 `rules/ apis/ decisions/` 等子目录）的目录即根；或含 `docs-knowledge-plan.md` 的目录。默认当前工作目录或 `D:\03PyDemo\Docs`。
2. **先读 `INDEX.md`**（再按需读 `README.md`、目标目录 `README.md`），**不要扫描全目录**——那正是这套库要消灭的行为。
3. 拿不准 schema / 命名 / 字数 / 该放哪个目录 → 读 `references/conventions.md`。
4. 要执行某类文档的具体增删改 → 读 `references/operations.md` 找对应分步配方。

## 操作路由
先判断 **操作类型**（Create / Read / Update / Delete）与 **文档类型**（规则 / 领域 / 算法 / 套路 / 接口 / 决策 / 架构 / 工程 / IPD 项目）。

### Create —— 新增文档
1. 按 `references/conventions.md` 的「目录地图」确定**放哪个目录**、用**哪个模板**、**就地填还是复制**。
2. 复制对应 `_template*`（或按其结构新建），命名遵循该区约定。
3. 填 frontmatter（删掉用不到的字段、`updated` = 今天、`status: draft`）与正文骨架；**删除模板里的 `<!-- 填写说明 -->` 注释、`<...>` 占位、以及「例：」示例行**（成品文档里不应残留模板指引）。
   - **例外——「先搭架子、后续逐步填」的骨架**（典型是 IPD 项目，见 operations.md §A10）：复制后只填 frontmatter 与登记，正文的模板指引/示例**保留**给后续填写者，不要删成空 TODO。
4. **登记**（关键）：在所在目录 `README.md` 清单加一行；若该任务/场景值得作入口，更新 `INDEX.md`；其余索引交给收尾脚本。
5. 接口含 v 目录与 CHANGELOG、ADR 编号、IPD 复制整目录、domain/algorithm 场景目录等**分型配方见 `references/operations.md` §A**。

### Read / Locate —— 查找
- 从 `INDEX.md`（任务/类型）路由到目录 → 用目录 `README.md` 定位具体文件 → 必要时用 `MANIFEST.yaml` 按 tag/关键词检索。
- **不要全库 grep 扫描**，那会绕过并劣化导航契约。回答「X 记在哪」时给出路径 + 一句定位依据。

### Update —— 修改
1. 编辑目标文档内容。2. `updated` 改成今天。3. 状态按生命周期流转（draft→stable；废弃见下）。
4. 改了标题/小节/路径 → 检查所在目录 `README.md` 清单与 `INDEX.md` 路由是否需同步。
5. **超长拆分**：正文超 ~3000 字 → 按主题拆成多篇并更新登记；README 超行数 → 精简。
6. **废弃（不物删）**：置 `status: deprecated` + 加 `superseded_by: <相对路径>`。
7. 接口升版见 `references/operations.md` §A5（建 v 目录 + 更新 CHANGELOG，不动 VERSIONS/tag）。

### Delete —— 删除
1. **先决策 deprecate vs delete**：曾被引用 / 有历史价值 / 可能被外链 → 优先**废弃**（Update.6）而非物删。确认无价值再删。
2. 删除文件。
3. **清理所有引用**（关键）：所在目录 `README.md` 清单、`INDEX.md` 路由、其它文档的 `related:` / `superseded_by:` 指向。
4. 完整删除清单见 `references/operations.md` §C。

## 收尾校验（每次写操作后必做）
在**技能目录**下运行（`<docs-root>` 换成实际文档根）：

```
python scripts/gen_manifest.py <docs-root>   # 先从 frontmatter 重生成 MANIFEST.yaml（它本就是脚本产物）
python scripts/check_docs.py  <docs-root>    # 再 lint：README/INDEX 行数、frontmatter、orphan、坏链
```

- `check_docs.py` 报 ERROR 必须修掉再收尾；WARN 评估后处理。
- 最后向用户**汇报**：动了哪些文件、同步了哪些索引（README / INDEX / MANIFEST）、`check_docs.py` 结果。

## 关键规则
- **先读 INDEX，不扫全库**——既快又守约。
- **没登记的文档不算建好**——文件写完 ≠ 完成，必须进所在目录 README（必要时 INDEX）。
- **orphan / 坏链是缺陷**——收尾 `check_docs.py` 暴露的要处理掉。
- **`updated` 每次必改**——改了内容就把日期改成今天。
- **`_template*` 与 `template.md` 只读**——只能复制改名，不能就地改成成品。
- **超长必拆**——单文件 ~3000 字、README 行数超限即拆/精简。
- **删前先想 deprecate**——有价值的优先废弃；删则把所有引用清干净。
- **范围外不越界**——不碰 git / tag / `VERSIONS.md` 发布行 / baseline 冻结，这些提示用户手动做。
