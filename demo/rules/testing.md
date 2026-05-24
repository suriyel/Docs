---
title: 测试规范
tags: [rules, testing]
status: stable
owners: ['@qa']
updated: 2026-05-24
---

# 测试规范

测试分层、门槛与运行方式。本文是仓库通用底线，跨 C++ 内核、Java 服务、Python 算法、TS 前端通用；某个 IPD 项目的专项测试计划（场景矩阵、外场验证、性能基线）见 ../ipd/ 各项目的 test-strategy，本文不重复。

## 测试分层

- 单元测试（约 70%）：纯函数与单一类/模块，无 I/O、无外部进程。算法核心（路径损耗、栅格插值、PCI mod 计算、邻区排序）必须有单元测试，且对数值结果做精度断言（给定 DEM 切片 + 工参，预测 RSRP 与黄金值误差 ≤ 0.1 dB）。
- 集成测试（约 25%）：跨组件协作。Java 服务用 Testcontainers 起 PostGIS、Redis、Kafka 验证真实查询/读写；C++ 内核与 Python 算法的端到端管线用真实小尺寸 DEM/GeoTIFF 样本（存于 `testdata/`，单文件 ≤ 5 MB）；Spark 作业用本地 `local[*]` 模式跑小数据集。
- 端到端 / 验收（约 5%）：前端用 Playwright 跑关键用户流（导入工参 → 选站 → 出覆盖预测图 → 导出）；后端用契约测试（基于 ../apis/ 的 OpenAPI）保证前后端接口一致。E2E 仅覆盖核心闭环，不堆砌。

## 门槛

- 覆盖率：行覆盖 ≥ 80%，分支覆盖 ≥ 70%（按模块统计，CI 强制）。计算内核 `kernel/` 与算法 `algo/` 核心包行覆盖 ≥ 90%。
- 新增/修改的产品代码必须带测试，PR 内覆盖率不得低于基线（diff 覆盖 ≥ 85%），否则 CI 失败。
- 修复缺陷必须先有一个能复现的失败用例，再提交修复（回归测试）。
- 禁止用跳过/忽略（`@Disabled`、`it.skip`、`@pytest.mark.skip`、`GTEST_SKIP`）规避失败；确需跳过须注明原因与关联 issue，且不计入通过数。
- 测试必须确定性：禁止依赖真实网络、当前时间、随机种子不固定；时间用可注入时钟，随机用固定 seed。

## 约定

- 测试文件/用例命名：C++ `*_test.cpp`（GoogleTest，`TEST(CoveragePredictorTest, ReturnsRsrpWithinToleranceForFlatTerrain)`）；Java `*Test.java`（JUnit 5，方法名 `methodUnderTest_condition_expectedResult`）；Python `test_*.py`（pytest，`test_compute_rsrp_<场景>_<期望>`）；TS `*.test.tsx`（Vitest + Testing Library）。用例名描述「条件 + 期望」，可读即文档。
- 测试数据 / mock：地形/工参样本统一放 `testdata/`，附 README 说明坐标系、来源与许可（脱敏，禁用真实运营商工参，见 security.md）；外部依赖（Kafka/Redis/PostGIS）集成层用 Testcontainers 真起，单元层 mock；mock 只替身边界依赖，禁止 mock 被测对象自身逻辑。
- 测试与生产代码分目录隔离，测试不得被生产代码 import。

## 运行

```
# 全量（聚合各语言）
make test

# 分语言
ctest --test-dir build                    # C++ (GoogleTest/CTest)
./gradlew test integrationTest jacocoTestCoverageVerification   # Java
pytest --cov=algo --cov-fail-under=80      # Python
pnpm test -- --coverage                    # TS (Vitest)
pnpm e2e                                    # 前端 E2E (Playwright)
```
