---
title: 编码风格
tags: [rules, coding-style]
status: stable
owners: ['@platform-arch']
updated: 2026-05-24
---

# 编码风格

本仓库统一的编码风格底线。RAN 规划平台跨 C++ 计算内核、Java 服务、Python 算法、TypeScript 前端，本文给出每种语言「必须遵守」的硬规则与机器检查工具，所有规则均以 CI 强制执行，本地通过 pre-commit 钩子拦截。

## 适用范围

- 语言 / 框架：C++17（计算内核 `kernel/`）、Java 17 + Spring Boot 3（服务 `services/`）、Python 3.11（算法脚本 `algo/`）、TypeScript 5 + React 18（前端 `web/`）。
- 例外：第三方 vendored 源码（`third_party/`、`web/vendor/`）、自动生成代码（PostGIS/GDAL 绑定、OpenAPI codegen 产物、`*.pb.go`/`*_pb2.py`）不纳入格式化与静态检查，需在各工具的 ignore 文件中显式排除。

## 规则

### 通用
- [ ] 文件一律 UTF-8 无 BOM，行尾 LF；`.gitattributes` 强制 `* text=auto eol=lf`。
- [ ] 单行不超过 120 列（C++/Java/Python/TS 统一）。
- [ ] 禁止提交被注释掉的成片代码、`TODO` 不带责任人（格式必须为 `TODO(@user): 说明`）、以及 `print`/`System.out`/`console.log` 调试输出（前端日志走 `logger`）。
- [ ] 浮点经纬度、海拔、RSRP/SINR 等物理量统一使用 `double`，禁止用 `float` 累积地形栅格计算（精度损失会放大覆盖预测误差）；坐标单位、角度单位（度/弧度）必须在变量名或注释中标明。

### C++（kernel/）
- [ ] 缩进 4 空格，禁用 Tab；大括号 Allman 之外统一用 K&R（随 clang-format 配置）。
- [ ] 头文件用 `#pragma once`；禁止 `using namespace` 出现在头文件作用域。
- [ ] 资源一律 RAII，裸 `new/delete` 禁用，所有权用 `std::unique_ptr`/`std::shared_ptr` 表达；GDAL/OGR 句柄用自定义 deleter 包装。
- [ ] 热点循环（栅格遍历、射线追踪）禁止在循环体内分配堆内存；clang-tidy 的 `performance-*` 全开。

### Java（services/）
- [ ] 缩进 4 空格；import 不得用通配符 `*`；禁止 `@Autowired` 字段注入，统一构造器注入。
- [ ] 受检异常不得吞掉（空 catch 块）；对外 REST 异常统一经 `@ControllerAdvice` 转换，禁止把堆栈直接返回客户端。
- [ ] DTO 用 `record`，实体类不可变字段加 `final`。

### Python（algo/）
- [ ] 缩进 4 空格；强制类型注解（公共函数签名 100% 标注），由 mypy 校验。
- [ ] 禁止可变默认参数；NumPy/Spark 计算禁止逐元素 Python 循环处理栅格，必须向量化或用 RDD/DataFrame 算子。

### TypeScript（web/）
- [ ] 缩进 2 空格；禁用 `any`（`@typescript-eslint/no-explicit-any` 报错级）；启用 `strict: true`。
- [ ] React 组件用函数式 + Hooks；副作用必须在 `useEffect` 内并声明依赖数组。

## 工具与配置

| 语言 | 格式化 | 静态检查 | 配置文件 |
| --- | --- | --- | --- |
| C++ | clang-format 17 | clang-tidy 17 | `.clang-format`、`.clang-tidy` |
| Java | Spotless（google-java-format） | Checkstyle 10 | `config/checkstyle/checkstyle.xml`、Gradle `spotless` 块 |
| Python | black 24 | ruff + mypy | `pyproject.toml`（`[tool.black]`/`[tool.ruff]`/`[tool.mypy]`） |
| TS | prettier 3 | eslint 9（flat config） | `.prettierrc`、`eslint.config.js` |

- 本地：`pre-commit run --all-files` 一键跑全部格式化与 lint；钩子配置见仓库根 `.pre-commit-config.yaml`。
- CI：`make lint` 聚合执行，任何 reformat diff 或 lint error 都使流水线失败（详见 code-review.md 的合并门槛）。
- 各语言专用命令：C++ `clang-format --dry-run --Werror`、`clang-tidy`；Java `./gradlew spotlessCheck checkstyleMain`；Python `black --check . && ruff check . && mypy algo`；TS `pnpm prettier --check . && pnpm eslint .`。

## 反例 → 正例

- 反例（Python，逐像素遍历 DEM 栅格导致超时）：
  ```python
  for i in range(rows):
      for j in range(cols):
          loss[i][j] = path_loss(dem[i][j], freq)
  ```
  正例（向量化）：
  ```python
  loss = path_loss(dem, freq)  # dem 为 np.ndarray，path_loss 内部用 np.where/广播
  ```

- 反例（C++，裸指针管理 GDAL 数据集，异常路径泄漏）：
  ```cpp
  GDALDataset* ds = (GDALDataset*)GDALOpen(path, GA_ReadOnly);
  process(ds);  // 抛异常则 ds 泄漏
  GDALClose(ds);
  ```
  正例（RAII）：
  ```cpp
  auto closer = [](GDALDataset* d){ if (d) GDALClose(d); };
  std::unique_ptr<GDALDataset, decltype(closer)> ds(
      static_cast<GDALDataset*>(GDALOpen(path, GA_ReadOnly)), closer);
  process(ds.get());
  ```
