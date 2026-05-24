# apis/

> 接口契约 + 示例。**按 API 版本物理并存**（v1/v2 同时在），区别于其它目录的 git 增量。

- internal/<api>/      自有接口：CHANGELOG.md + v1/ + v2/ ...
- external/<vendor>/   三方接口用法：usage.md + examples.md + CHANGELOG.md

## 约定
- 调用前先看 <api>/CHANGELOG.md 确认当前生效版本与兼容期
- 出新版本：新建 v<n+1>/ 并更新 CHANGELOG.md（见 ../INDEX.md「升级接口」）

模板见 internal/_template-api/、external/_template-vendor/。
