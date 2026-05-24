# ipd/

> IPD 流程产物，按项目归档：一个项目一个目录，目录名带版本号。

## 项目清单
| 项目 | 状态 | 说明 |
|---|---|---|
| projects/_template/ | template | 复制此骨架建新项目 |
| projects/2025Q1-coverage-prediction-v2.0/ | active | 5G 覆盖预测引擎 v2.0：分布式计算+射线追踪+瓦片化 |
| projects/2024Q4-site-planning-v1.0/ | baseline | 站点规划工具 v1.0：自动选址/共址/成果导出 |
<!-- 新项目在此登记一行。在研=active，发布后=baseline。 -->

## 命名约定
`projects/<YYYYQn>-<topic>-v<N>.<n>/`　例：`projects/2025Q1-payment-v2.0/`

## 项目内结构（IPD 三阶段）
- `plan/`    prd.md / sdd.md / test-strategy.md
- `develop/` ar/（需求与特性规格）+ api-spec/（项目期接口规格）
- `verify/`  system / performance / reliability 测试报告

> 注：`develop/api-spec/` 是项目期接口规格；验收稳定后沉淀进 `../apis/<api>/vN/`。
