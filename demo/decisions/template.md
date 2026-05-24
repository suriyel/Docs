---
title: <NNNN. 决策标题>
tags: [adr]
status: proposed          # proposed | accepted | superseded | deprecated
superseded_by:            # 被取代时填 NNNN-*.md
updated: <YYYY-MM-DD>
---

# <NNNN>. <决策标题>

> ADR 模板：复制本文件为 `NNNN-<short-title>.md`，编号递增。（填好后删除本引用块）

<!-- 填写说明：
     · ADR 记「决策本身」——一篇一个决策，定稿后不改正文，新决策另起一篇并互链。
     · status 是决策生命周期（非评审纪要）；被取代时改 superseded 并填 superseded_by。
     · 填写后删除所有 <!-- 指引 -->、<...> 占位与「例：」示例行。 -->

## 状态
<proposed / accepted / superseded by NNNN>
例：accepted（2025-03 起生效）

## 背景（Context）
<!-- 当时面临的问题、约束、驱动因素；为什么需要做这个决策。 -->
<...>
例：下单需保证幂等，团队在「分布式锁」与「幂等键+唯一索引」之间选型；现有无 Redis 锁基建。

## 决策（Decision）
<!-- 我们决定做什么，一句话能说清的结论 + 关键做法。 -->
<...>
例：采用 idempotency_key + DB 唯一索引实现幂等，冲突即返回首单结果。

## 后果（Consequences）
<!-- 正反两面都要写，便于后人理解代价。 -->
- 正面：<...>
  例：无额外组件依赖，实现简单，强一致。
- 负面 / 代价：<...>
  例：依赖 DB 唯一索引，热点键下有写放大；需业务方传稳定幂等键。

## 备选方案（Alternatives）
<!-- 考虑过但没选的方案 + 落选原因。 -->
- <方案 A>：<为何没选>
  例：分布式锁——需引入 Redis 基建，运维成本高，锁超时边界复杂。
- <方案 B>：<为何没选>
