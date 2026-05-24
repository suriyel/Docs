# 知识库管理 操作配方

> 各操作的分步配方。先按文档类型找 Create 配方；改 / 删见对应节。
> 目录：A. Create 分型 · B. Update · C. Delete · D. Locate

通用 Create 4 步（适用所有类型）：
**选目录+模板**（见 `conventions.md` §2）→ **复制/新建并命名** → **填 frontmatter**（删冗余字段、`updated`=今天、`status: draft`）+ **正文骨架**（删 `<...>` 占位、`<!-- 填写说明 -->`、以及「例：」示例行）→ **登记**（所在目录 `README.md`，必要时 `INDEX.md`）。

## A. Create 分型配方

### A1. 规则 `rules/`
既有 `coding-style.md` 等 7 篇为**就地填充**。新增规则 → 仿写一篇 `<topic>.md`，并在 `rules/README.md` 清单加一行「`<topic>.md`　一句话」（保持 ≤30 行）。

### A2. 领域 `domain/<scenario>/` ｜ A3. 算法 `algorithms/<scenario>/`
1. 复制 `_template-scenario/` 整目录为 `<scenario>/`。
2. 填 `overview.md`（场景入口：`scenario` 字段、title、`updated`=今天）。
3. 新增主题 → 复制 `_template-topic.md`（或 `_template-algorithm.md`）为 `<topic>.md`，并登记进 `overview.md` 的「本场景文档」清单。
4. 在 `domain/README.md`（或 `algorithms/README.md`）的清单里加上该场景。

### A4. 套路 `playbooks/<pattern>/`
复制 `_template-pattern/` 为 `<pattern>/`，把 `_template-playbook.md` 填成 `<playbook>.md`（步骤要具体到「在哪改、改什么」）；在 `playbooks/README.md` 加一行。高频套路优先建设。

### A5. 自有接口 `apis/internal/<api>/`
- **新接口**：复制 `_template-api/` 为 `<api>/`；填 `v1/spec.openapi.yaml` + `v1/examples.md` + `CHANGELOG.md`；在 `apis/README.md` 登记。
- **接口升版 v\<n+1\>**：在 `<api>/` 下新建 `v<n+1>/`（可复制现有 `v<n>/` 起步），更新 `<api>/CHANGELOG.md`（新版转 current、旧版转 deprecated + 兼容期 + 下线计划）。**不动 `VERSIONS.md`、不打 tag。**

### A6. 三方接口 `apis/external/<vendor>/`
复制 `_template-vendor/` 为 `<vendor>/`，填 `usage.md` / `examples.md` / `CHANGELOG.md`；在 `apis/README.md` 登记。

### A7. 技术决策 ADR `decisions/`
1. 看 `decisions/` 现有最大编号 +1（如已有 `0001-…` → 新建 `0002-…`）。
2. 复制 `template.md` 为 `NNNN-<short-title>.md`。
3. 填 Status / Context / Decision / Consequences / Alternatives，`updated`=今天。
4. 在 `decisions/README.md` 加一行作为 ADR 索引（便于人读，也避免 orphan）。

### A8. 架构 `architecture/`
- 三方件：复制 `third-party-usage/_template-lib.md` 为 `<lib>.md`。
- 约束：复制 `constraints/_template-constraint.md` 为 `<constraint>.md`。
- 各自在同目录 `README.md` 登记。

### A9. 工程 `engineering/`
复制 `_template-topic.md` 为 `<topic>.md`，或在 `build-deploy/` 等子目录下新增；在 `engineering/README.md` 登记。

### A10. IPD 项目 `ipd/projects/`
复制**整个** `_template/` 为 `<YYYYQn>-<topic>-v<N>.<n>/`；在 `ipd/README.md` 项目表登记一行（状态 `active`）；按阶段逐步填 `plan/` `develop/` `verify/`。
**注意**：IPD 项目是「先搭架子、后续逐步填」——复制后**只**填各文件 frontmatter（`project`/`updated`/`status: draft`、标题里的 `<项目>`）并登记；正文的模板指引与「例：」示例**保留**给后续填写者，**不要**删成空 TODO 骨架（这点与一般成品文档相反）。

## B. Update 配方
1. 编辑内容。
2. `updated` = 今天。
3. 状态流转：`draft → stable`（稳定后）；废弃见下。
4. 动了标题 / 小节 / 路径 → 检查所在目录 `README.md` 清单与 `INDEX.md` 路由是否要同步。
5. **超长拆分**：正文 > ~3000 字 → 按主题拆成多篇，更新登记与 `overview.md`/README；README 超行数 → 精简。
6. **废弃（保留不删）**：`status: deprecated` + `superseded_by: <相对路径>`（指向取代它的新文）；新文可在正文反向说明它替代了谁。

## C. Delete 配方
**决策树**：被引用 / 有历史价值 / 可能被外链 → 优先**废弃**（B.6）而非物理删除。确认无价值再继续物删。
**删除清理清单**（缺一即留下坏链 / orphan）：
- [ ] 删除文件
- [ ] 所在目录 `README.md` 清单去掉该行
- [ ] `INDEX.md` 路由若引用了它 → 改 / 删
- [ ] 其它文档 `related:` / `superseded_by:` 指向它的 → 改掉
- [ ] 跑 `scripts/gen_manifest.py` 重生成 `MANIFEST.yaml`
- [ ] 跑 `scripts/check_docs.py` 确认无坏链 / orphan

## D. Locate 配方
`INDEX.md`（按任务/类型）→ 目录 `README.md`（定位文件）→ 必要时 `MANIFEST.yaml`（按 tag / 关键词）。
回答给出**路径 + 一句定位依据**。不要全库 grep 扫描。
