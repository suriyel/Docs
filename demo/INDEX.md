# 任务索引

> 第二层·任务路由表，是 agent 的**唯一固定入口**：先读本文件找路径，禁止扫描全目录。
> `<...>` 为占位符，按实际替换。每条路由只列「读哪几篇、什么顺序」，不展开内容。
> 本库为「无线网规(RAN)平台」演示数据：`<current>` 可取 `ipd/projects/2025Q1-coverage-prediction-v2.0/`，`<scenario>` 如 `domain/coverage-planning/`，相关接口如 `apis/internal/coverage-prediction/`。

## 实现新功能
1. ipd/projects/<current>/plan/prd.md       # 需求
2. ipd/projects/<current>/plan/sdd.md       # 总体设计
3. domain/<scenario>/                        # 业务语义
4. apis/internal/<related>/v<n>/             # 相关接口
5. playbooks/                                # 命中套路则用
6. rules/                                    # 提交前对照

## 修 bug
1. engineering/build-deploy/                 # 若构建 / 部署相关
2. architecture/third-party-usage/<lib>.md   # 若三方件相关
3. decisions/                                # 理解"为什么这么写"

## 调用接口
1. apis/internal/<api>/CHANGELOG.md          # 先确认版本
2. apis/internal/<api>/v<n>/

## 新增接口
playbooks/add-api/

## 升级接口（v2 → v3）
1. apis/internal/<api>/v2/                   # 现状
2. 新建 apis/internal/<api>/v3/
3. 更新 apis/internal/<api>/CHANGELOG.md
4. 重大变更 → decisions/NNNN-*.md

## 接入新三方件
1. architecture/third-party-usage/README.md  # 已有范式
2. 新建 architecture/third-party-usage/<lib>.md
3. 重大选型 → decisions/

## 写测试报告
1. ipd/projects/<current>/plan/test-strategy.md
2. 历史参考 ipd/projects/<相似项目>/verify/
3. 产出 ipd/projects/<current>/verify/

## 启动新项目
1. 复制 ipd/projects/_template/
2. 改名 ipd/projects/<YYYYQn>-<topic>-v<N>.<n>/

## 回溯历史版本
1. VERSIONS.md 查 git tag
2. git checkout release-v<N>.<n>

## 项目基线冻结（发布）
1. ipd/projects/<project>/ frontmatter status → baseline
2. VERSIONS.md 标 released
3. git tag release-v<N>.<n>
