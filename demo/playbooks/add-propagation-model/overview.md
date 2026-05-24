---
title: 新增传播模型套路
scenario: add-propagation-model
tags: [playbook]
status: stable
owners: ['@ran-planning']
updated: 2026-05-24
---

# 新增传播模型套路

> 一句话：从实现 C++ 模型插件、注册到内核、配置频段路由、补文档到 CW 路测校正，把一个新传播模型完整接入覆盖预测内核。

## 适用场景

需要引入一类新的路径损耗模型时用，例如新增 3GPP 38.901 UMa/UMi（覆盖 5G n78 3.5 GHz）、新增某厂商私有 SPM 变体、或把现有经验模型替换为本地修正版。模型必须实现成「计算内核插件」、能在覆盖预测的逐栅格求值阶段被频段路由调用。

不适用：只是改某个已注册模型的系数（直接走 ../config-adaptation/overview.md 调配置即可）；只补一次性 CW 校正（走 ../../algorithms/propagation-model/model-calibration.md 的回归流程，不必新建插件）。

## 步骤

1. [ ] 先读上游契约：通读 `../../algorithms/propagation-model/overview.md` 的方案选型，确认新模型与现有 Hata/COST231/射线追踪的频段分工，并对照 `../../algorithms/coverage-prediction/rsrp-computation.md` 里 `model.path_loss(freq, hb, h_m, d, clutter)` 的调用签名——新插件的入参/出参必须与该签名一致，否则无法被 `rasterize` 编排调用。

2. [ ] 落算法文档（先文档后码）：在 `../../algorithms/propagation-model/` 新建一篇模型文档（以 UMa 38.901 为例即 `uma-38901.md`），照同目录 `okumura-hata.md` 的小节写「输入/输出、思路（含公式与伪代码）、复杂度、边界与取舍」，frontmatter 的 scenario 填 `propagation-model`。明确标注适用频段与近场/越界退化行为，这是后续频段路由的判据来源。

3. [ ] 实现 C++ 内核插件：在计算内核插件目录 `kernel/propagation/plugins/` 下新建模型源文件（如 `uma_38901.cpp` / `uma_38901.h`），继承公共抽象基类 `PropagationModel`（位于 `kernel/propagation/PropagationModel.h`），实现 `double pathLoss(const LinkGeometry& geo, ClutterType clutter) const` 纯虚函数。把第 2 步文档里的公式 1:1 落到代码，常数项不要硬编码——读取构造时注入的参数结构体，便于后续校正覆盖。

4. [ ] 注册插件：在内核注册表 `kernel/propagation/ModelRegistry.cpp` 的 `registerBuiltinModels()` 里追加一行，形如 `registry.add("uma-38901", [](auto& p){ return std::make_unique<Uma38901Model>(p); });`，用模型名字符串作 key（与第 5 步配置里的 `model` 字段对应）。同步在 `kernel/propagation/CMakeLists.txt` 把新源文件加入 `SOURCES`。

5. [ ] 接配置与频段路由：在 `apis/internal/coverage-prediction` 对应服务的模型配置 `config/propagation-models.yaml` 增加该模型条目（默认参数、`freq_min`/`freq_max` 适用频段、`clutter_corrections` 地物修正表），并在频段路由表 `config/model-routing.yaml` 按频段把目标频点指向新模型 key；若需对外暴露选择项，按 ../config-adaptation/overview.md 走配置项流程，敏感项遵循 `../../rules/security.md`。

6. [ ] 补单元与一致性测试：在 `kernel/propagation/tests/` 新增对应测试文件（如 `test_uma_38901.cpp`）加单点用例（取文档里几个已知输入手算 PL 比对），并加一条频段路由测试，断言给定频点能路由到新插件。遵循 `../../rules/testing.md`，保证 CI 内核测试通过。

7. [ ] CW 路测校正：模型上线前必须本地标定。按 `../../algorithms/propagation-model/model-calibration.md` 用 CW 路测样本对新模型的截距/斜率/地物修正项做最小二乘回归，把校正后参数写回第 5 步的 `propagation-models.yaml`，并把回归得到的阴影衰落标准差 σ 配置到 RSRP 阶段（见 `rsrp-computation.md`），形成闭环。要求验证集 RMSE ≤ 8 dB、均值误差 μ 接近 0。

8. [ ] 登记与变更记录：在 `../../algorithms/propagation-model/overview.md` 的「本场景文档」清单追加新模型条目；在覆盖预测 API 的 `apis/internal/coverage-prediction/CHANGELOG.md` 记录「新增可选模型」这一行为（若它改变了对外可选项）。重大选型差异另起 ADR 见 `../../decisions/`。

## 检查清单

- [ ] 模型算法文档（如 `uma-38901.md`）已建，公式/边界/适用频段齐全，已登记进 propagation-model/overview.md 清单。
- [ ] C++ 插件实现 `pathLoss` 签名与 rsrp-computation.md 的 `model.path_loss` 调用一致，参数走注入不硬编码。
- [ ] 插件已在 `ModelRegistry.cpp` 注册、源文件已进 `CMakeLists.txt`，模型名 key 与配置一致。
- [ ] `propagation-models.yaml` 默认参数与 `model-routing.yaml` 频段路由就绪，越界频段不会误路由到本模型。
- [ ] 单点用例与频段路由测试通过；CI 内核测试绿。
- [ ] 已完成 CW 路测校正，验证集 RMSE ≤ 8 dB、μ≈0，σ 已回填到 RSRP 阶段。
- [ ] CHANGELOG/ADR（如适用）已记，`check_docs.py` 无 ERROR。
