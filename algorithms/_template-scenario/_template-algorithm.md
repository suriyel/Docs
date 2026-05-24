---
title: <算法名>
scenario: <scenario>
tags: [algorithm, <scenario>]
status: draft
updated: <YYYY-MM-DD>
---

# <算法名>

> 一句话：本算法做什么、用在哪。（填好后删除本引用块）

<!-- 填写说明：
     · 讲清「输入 → 处理 → 输出」与复杂度；实现细节链接代码，勿贴大段源码。
     · 复制改名 <algorithm>.md，并在 overview.md「本场景文档」登记一行。
     · 填写后删除所有 <!-- 指引 -->、<...> 占位与「例：」示例行。 -->

## 输入 / 输出
- 输入：<...>
  例：商品列表 items[]（含 score 多维特征）、TopK 的 K。
- 输出：<...>
  例：按综合权重降序的前 K 个商品 id。

## 思路
<!-- 关键步骤 / 伪代码。 -->
<...>
例：
```
maintain a min-heap of size K
for each item: score = w·features
  if heap.size < K: push
  elif score > heap.top: pop; push
return heap sorted desc
```

## 复杂度
- 时间：<...>　空间：<...>
  例：时间 O(N logK)；空间 O(K)。

## 边界与取舍
<!-- 退化场景、近似与精确的取舍、数值/溢出注意。 -->
<...>
例：K 接近 N 时退化为全排序，此时改用快排更优；score 相等按 id 稳定排序。
