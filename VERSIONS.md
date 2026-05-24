# 版本 ↔ git tag 映射

> 除 API 外，所有内容走单主线；发布时打 tag `release-vN.n`，回溯靠 `git checkout`。
> 少数版本差异用文档 frontmatter 的 `since` / `deprecated_in` 标注。
> 本表为模板，发布首个版本时替换下面的占位行。

| 版本 | git tag | 发布日期 | 对应 IPD 项目 | 状态 | 说明 |
|---|---|---|---|---|---|
| v\<N\>.\<n\> | release-v\<N\>.\<n\> | \<YYYY-MM-DD\> | \<YYYYQn-topic-vN.n\> | planned / released / deprecated | \<一句话\> |

## 版本管理约定（摘自规划 §6）

| 行为 | 操作 |
|---|---|
| 平常演进 | 直接改文档，正常 commit |
| 发布版本 | `git tag release-vN.n` + 本表加行（状态 `released`）+ 对应 IPD 项目 `status: baseline` |
| 回溯历史 | `git checkout release-vN.n`（或在 GitHub 切 tag 浏览） |
| 文档过时但保留 | 文档 frontmatter 置 `status: deprecated` 并加 `superseded_by` |
| API 出新版本 | 新建 `apis/<api>/v<n+1>/` 并更新该 API 的 `CHANGELOG.md` |
| Hotfix 已发布版本 | 切 `release-vN.n` 分支改，改完打新 tag `release-vN.n.1` |
| 文档大幅重写 | 直接改，靠 git history 看历史；如需明确替代关系，旧文置 `deprecated` |
