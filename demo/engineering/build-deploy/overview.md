---
title: 构建与部署总览
tags: [engineering, build, deploy]
status: stable
updated: 2026-05-24
---

# 构建与部署总览

RAN 规划平台由四类技术栈组成：C++ 计算内核（栅格覆盖计算）、Java/Spring 业务服务、Python 数据/算法服务、TS/React 前端。本文给出多模块构建、容器化、K8s 部署、Spark 作业发布与环境矩阵的统一约定。

## 背景 / 现象

各栈构建链路不同，历史上出现过「本地能跑、CI 失败」「镜像里 GDAL 版本与编译期不一致导致 SIGSEGV」「前端打包内存溢出」等问题。统一约定后，全量构建（4 个模块 + 镜像）在 CI 上约 18 分钟，缓存命中时约 6 分钟。

## 做法 / 排查步骤

### 1. C++ 计算内核（kernel/）
使用 CMake + Conan，编译器固定 GCC 12，C++20。

```bash
conan install . --output-folder=build --build=missing -s build_type=Release
cmake -B build -S . -DCMAKE_BUILD_TYPE=Release -DCMAKE_TOOLCHAIN_FILE=build/conan_toolchain.cmake \
      -DENABLE_AVX2=ON -DGDAL_ROOT=/opt/gdal-3.8
cmake --build build -j"$(nproc)" --target ran_kernel
ctest --test-dir build --output-on-failure
```

关键依赖：GDAL 3.8、PROJ 9.3、Eigen 3.4、oneTBB。GDAL/PROJ 版本必须与运行镜像完全一致，否则栅格读写 ABI 不兼容。产物为 `libran_kernel.so` 与 JNI 桥 `libran_jni.so`，供 Java 通过 JNA 调用。

### 2. Java/Spring 服务（services/）
Maven 多模块（`mvn -T 1C -pl coverage-api,task-orchestrator -am`），JDK 21、Spring Boot 3.2。

```bash
mvn -T 1C clean verify -Pci -Dmaven.test.failure.ignore=false
mvn -pl coverage-api spring-boot:build-image -Dspring-boot.build-image.imageName=registry.local/ran/coverage-api:${GIT_SHA}
```

用 Paketo buildpack 出镜像，JVM 容器参数依赖 `-XX:MaxRAMPercentage=70`，不写死 `-Xmx`，避免与 K8s limit 脱节。

### 3. Python 服务（pyservices/）
Poetry 锁定依赖，Python 3.11。

```bash
poetry install --no-root --sync
poetry run pytest -q --cov=ran_py --cov-fail-under=80
poetry run ruff check . && poetry run mypy ran_py
docker build -f deploy/python.Dockerfile -t registry.local/ran/algo-svc:${GIT_SHA} .
```

镜像基于 `python:3.11-slim`，需 `apt-get install -y libgdal-dev=3.8.*`，保证与 C++ 内核栅格库版本对齐。

### 4. 前端（web/）
pnpm + Vite + React 18 + TypeScript 5。

```bash
pnpm install --frozen-lockfile
NODE_OPTIONS=--max-old-space-size=4096 pnpm build   # 地图组件体积大，需提高堆上限
pnpm test -- --run
```

产物经 Nginx 镜像分发，开启 gzip/brotli，瓦片相关 chunk 单独 split。

### 5. 容器化与镜像规范
- 统一基础镜像走内网 `registry.local`，禁止直接拉公网。
- 镜像 tag 用 `${GIT_SHA}`（不可变），环境晋升靠 retag，不重新构建。
- 镜像扫描：`trivy image --severity HIGH,CRITICAL --exit-code 1 <image>`，阻断高危。

### 6. K8s 部署
Helm chart 在 `deploy/charts/`，按环境用 values 覆盖。

```bash
helm upgrade --install coverage-api deploy/charts/coverage-api \
  -f deploy/charts/coverage-api/values-prod.yaml \
  --set image.tag=${GIT_SHA} --namespace ran-prod --atomic --timeout 5m
```

`--atomic` 保证失败自动回滚。计算内核以 DaemonSet 形式在带 AVX2 标签的节点（`nodeSelector: cpu-avx2=true`）调度，配 `resources.requests.cpu` 与 hugepages。回滚用 `helm rollback coverage-api <REVISION>`。

### 7. Spark 作业发布
覆盖批量预测作业打成 fat-jar / Python wheel，提交到 Spark on K8s。

```bash
spark-submit --master k8s://https://k8s-api:6443 --deploy-mode cluster \
  --conf spark.kubernetes.container.image=registry.local/ran/spark-coverage:${GIT_SHA} \
  --conf spark.executor.instances=20 --conf spark.executor.memory=8g \
  --conf spark.kubernetes.namespace=ran-batch \
  local:///opt/jobs/coverage-batch.jar --date 2026-05-24
```

作业镜像内置 GDAL 与计算内核 `.so`，版本同样需对齐。

## 注意事项
- GDAL/PROJ 在「编译期、Python 镜像、Spark 镜像、K8s 运行节点」四处版本必须一致，是最高频故障源；CI 中加 `gdalinfo --version` 断言。
- 镜像不可变 + retag 晋升，禁止「同 tag 重新 push」，否则 K8s 缓存导致版本漂移。
- 环境矩阵见下：

| 环境 | 命名空间 | 节点池 | 副本 | 数据 |
|------|----------|--------|------|------|
| dev | ran-dev | 通用 | 1 | 抽样栅格 |
| test | ran-test | 通用 | 2 | 脱敏全量 |
| prod | ran-prod | AVX2 + hugepages | ≥3 | 生产栅格 |
