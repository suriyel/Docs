# apis/

> 接口契约 + 示例。**按 API 版本物理并存**（v1/v2 同时在），区别于其它目录的 git 增量。

## 自有接口 internal/<api>/（CHANGELOG.md + v1/ + v2/）
- projects/             规划工程管理：创建/查询/克隆/删除
- sites/                站点与小区：CRUD、参数、批量导入
- coverage-prediction/  覆盖预测任务：提交/查询/结果栅格
- submissions/          规划成果提交：提交单/审批/驳回/撤回

## 三方接口 external/<vendor>/（usage.md + examples.md + CHANGELOG.md）
- map-tile/     地图瓦片服务
- dem-terrain/  DEM 地形高程数据
- omc-import/   网管 OMC 工参导入

## 约定
- 调用前先看 <api>/CHANGELOG.md 确认当前生效版本与兼容期
- 出新版本：新建 v<n+1>/ 并更新 CHANGELOG.md（见 ../INDEX.md「升级接口」）

模板见 internal/_template-api/、external/_template-vendor/。
