---
title: 命名规范
tags: [rules, naming]
status: stable
owners: ['@platform-arch']
updated: 2026-05-24
---

# 命名规范

统一各类标识符的命名约定。命名要表达「业务含义 + 物理量单位」，RAN 领域内凡涉及频率、角度、坐标、电平的标识符必须自带单位或在团队术语表（见 ../domain/）中有固定缩写。下列均为硬约定，由各语言 lint 规则与命名检查脚本强制。

## 文件与目录

- C++：源文件 `snake_case.cpp/.h`，一个主类一文件，文件名与主类名对应（`coverage_predictor.cpp` ↔ `CoveragePredictor`）。
- Java：`UpperCamelCase.java`，包名全小写点分（`com.ranplan.coverage.service`），目录与包名一致。
- Python：模块/包 `snake_case.py`、`snake_case/`；脚本入口 `cli_*.py`。
- TypeScript：React 组件文件 `PascalCase.tsx`（`SitePlannerMap.tsx`），非组件模块 `camelCase.ts`，Hook 文件 `useXxx.ts`。
- 资源/配置：`kebab-case`（`coverage-predict.yaml`、`pci-plan.config.json`）。
- 测试文件：见 testing.md（C++ `*_test.cpp`、Java `*Test.java`、Python `test_*.py`、TS `*.test.tsx`）。

## 变量 / 函数

- C++：变量/函数 `snake_case`，成员变量后缀下划线 `dem_tile_`；函数用动词开头（`compute_path_loss`、`load_dem_tile`）。
- Java：变量/方法 `lowerCamelCase`，方法动词开头（`predictCoverage`、`buildPciPlan`）；布尔方法用 `is/has/can` 前缀。
- Python：`snake_case`，函数动词开头（`compute_rsrp`、`tile_to_wgs84`）；布尔变量 `is_`/`has_` 前缀。
- TS：`camelCase`，事件处理函数 `handleXxx`，布尔 `isXxx`。
- 单位后缀强制：频率 `_mhz`、距离 `_m`/`_km`、角度 `_deg`/`_rad`、电平 `_dbm`/`_db`、坐标 `_lat`/`_lon`/`_x`/`_y`。例：`center_freq_mhz`、`antenna_azimuth_deg`、`rsrp_dbm`。禁止裸 `freq`、`angle`、`height` 这类无单位名。

## 类 / 类型 / 接口

- 类/类型（C++/Java/TS）`UpperCamelCase`：`CoveragePredictor`、`DemTile`、`PciPlan`、`NeighborRelation`。
- Java Spring 分层后缀固定：`*Controller`、`*Service`、`*ServiceImpl`、`*Repository`、`*Dto`、`*Config`；禁止接口名加 `I` 前缀。
- TS：接口/类型 `UpperCamelCase`，React Props 类型 `XxxProps`，泛型参数单大写字母或 `TXxx`。
- Python：类 `UpperCamelCase`，`@dataclass`/Pydantic 模型同理；异常类以 `Error` 结尾（`DemTileNotFoundError`）。

## 常量 / 枚举

- C++：编译期常量 `kUpperCamel`（`kEarthRadiusM`），宏（仅限不可避免时）`UPPER_SNAKE`；`enum class` 名 `UpperCamelCase`、枚举值 `UpperCamelCase`。
- Java：`static final` 常量 `UPPER_SNAKE_CASE`（`MAX_NEIGHBOR_COUNT`）；枚举类型 `UpperCamelCase`、枚举常量 `UPPER_SNAKE`（`Band.BAND_N78`）。
- Python：模块级常量 `UPPER_SNAKE_CASE`（`DEFAULT_TILE_SIZE_M`）；`Enum` 成员 `UPPER_SNAKE`。
- TS：常量 `UPPER_SNAKE_CASE` 或 `as const` 字面量；枚举尽量用联合字面量类型替代。
- 领域枚举取值统一对齐 3GPP 术语：频段用 `BAND_N78`/`BAND_B3`，制式用 `LTE`/`NR`，禁止自造缩写。

## 分支 / tag

- 分支：`feature/<jira-id>-<topic>`、`fix/<jira-id>-<topic>`、`hotfix/<jira-id>-<topic>`、`chore/<topic>`、`docs/<topic>`，topic 用 `kebab-case`（`feature/RAN-1234-pci-conflict-check`）。主线为 `main`，单主线模型见 git-workflow.md。
- tag：`release-vN.n`、hotfix 增量 `release-vN.n.1`，版本约定以 ../VERSIONS.md 为准，本文不重复。
