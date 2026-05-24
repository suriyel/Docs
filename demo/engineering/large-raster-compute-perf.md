---
title: 大栅格覆盖计算性能调优
tags: [engineering, performance]
status: stable
updated: 2026-05-24
---

# 大栅格覆盖计算性能调优

C++ 内核对一个城市级 DEM 栅格（约 30000 × 30000 像元、10m 分辨率）做单基站覆盖预测，含视线遮挡（LOS）与 Okumura-Hata/射线追踪传播。早期单站全图计算约 12 秒，批量万站不可接受。本文记录把单站降到约 1.1 秒的调优过程：SIMD、内存/IO、分块并行。

## 背景 / 现象

`perf top` 显示热点集中在三处：DEM 高程双线性插值、逐像元路径损耗指数运算、以及大量 minor page fault（DEM 文件 mmap 后随机访问）。`valgrind --tool=cachegrind` 报 LLC miss 率高达 18%，说明访存模式是主要瓶颈，而非纯计算。

## 做法 / 排查步骤

1. 先量化基线，别凭感觉。用 `perf stat -e cycles,instructions,cache-misses,L1-dcache-load-misses ./ran_kernel bench --site=BS001` 记录 IPC 与 cache-miss；用 `perf record -g` + `perf report` 定位函数级热点。基线 IPC 仅 0.9，cache-miss 显著。

2. 改访存布局，让 SIMD 有意义。原始 DEM 按行存（GeoTIFF strip），射线方向访问跨行导致 cache 抖动。改为 **Tile 化重排**：用 GDAL 把 DEM 预处理成 256×256 块状 TIFF —— `gdal_translate -co TILED=YES -co BLOCKXSIZE=256 -co BLOCKYSIZE=256 -co COMPRESS=DEFLATE dem.tif dem_tiled.tif`。计算时按块加载，块内访问连续，L1 miss 从 12% 降到 3%。

3. 向量化热点循环。路径损耗与插值循环用 AVX2（256-bit，一次处理 8 个 float32）。关键是结构改 SoA（结构体数组改数组的结构体），让 `_mm256_load_ps` 对齐加载：
   ```cpp
   for (int i = 0; i < n; i += 8) {
       __m256 d   = _mm256_load_ps(&dist[i]);     // 32 字节对齐
       __m256 ld  = _mm256_fmadd_ps(k1, log256_ps(d), k0);  // 20log10(d)+C
       _mm256_store_ps(&loss[i], ld);
   }
   ```
   `log10` 用多项式近似的向量版（精度 0.01 dB 内可接受）。编译加 `-O3 -march=x86-64-v3 -ffast-math`，并用 `-fopt-info-vec` 确认循环确实被向量化。此步单站从约 8s 降到 3.5s。

4. 分块并行，绑核避免争抢。用 oneTBB `parallel_for` 按 tile 划分任务，块间无依赖：
   ```cpp
   tbb::parallel_for(tbb::blocked_range<int>(0, num_tiles),
       [&](const auto& r){ for (int t = r.begin(); t < r.end(); ++t) compute_tile(t); });
   ```
   线程数设为物理核数（`nproc` 但排除超线程，`taskset -c 0-15`），避免 NUMA 跨节点访存。32 核机器上 8 站并发时，用 `numactl --cpunodebind=0 --membind=0` 把 DEM 内存与线程绑同一 NUMA 节点，吞吐再提升约 25%。

5. 减少 IO 与重复加载。同一区域多站共享 DEM，做进程内 LRU 缓存（按 tile 缓存，约 512MB 上限）并对 DEM 文件用 `madvise(MADV_WILLNEED)` 预取；大批量时改 `MADV_SEQUENTIAL`。冷启动 IO 从 2.1s 降到 0.3s（热缓存近 0）。

6. 回归验证。每次改动跑 `ctest` 数值回归（与黄金结果逐像元比对，容差 ±0.5 dB），并重跑 `perf stat` 确认 IPC 提升。最终单站 1.1s、IPC 2.4、LLC miss 2.7%。

## 注意事项
- `-ffast-math` 会改变浮点结合性，务必有数值回归基线兜底，确认覆盖结果在容差内，否则会出现「快但错」的覆盖图。
- AVX2 二进制不能跑在无 AVX2 的节点，否则 `SIGILL`。部署侧靠 `nodeSelector: cpu-avx2=true` 约束，或运行时 `__builtin_cpu_supports("avx2")` 降级到标量路径。
- LRU 缓存上限要随容器 memory limit 设，不能写死；否则多站并发时 OOMKilled。建议设为 limit 的 30%~40%。
- Tile 重排是预处理一次性成本，应在数据入库阶段做，不要放进每次计算的热路径。
