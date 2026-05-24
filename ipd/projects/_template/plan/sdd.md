---
title: <项目> 总体设计
phase: plan
project: <YYYYQn-topic-vN.n>
tags: [sdd, design]
status: draft
owners: ['@<负责小组>']
updated: <YYYY-MM-DD>
related:
  - prd.md
  - ../develop/ar/
---

# <项目> 总体设计（SDD）

> 一句话：实现 PRD 的总体技术方案。（填好后删除本引用块）

<!-- 填写说明：
     · 写总体方案，不下钻到单需求/特性细节（需求-特性细化放 ../develop/ar/）。
     · 视为已定稿设计文档，不记评审过程。
     · 填写后删除所有 <!-- 指引 -->、<...> 占位与「例：」示例行。 -->

## 方案概述
<!-- 一段话说清整体思路：用什么手段、解决 PRD 的哪些目标。 -->
<...>
例：引入消息队列将下单与履约解耦，写入 pending 订单后异步消费扣减库存，达成削峰与最终一致。

## 架构
<!-- 组件 / 数据流 / 边界；可贴图链接。说清各组件职责与交互。 -->
<...>
例：
- 组件：order-api（接单落 pending）、MQ（order-created）、order-consumer（扣库存/改单态）、order-query（查询）
- 数据流：client → order-api → MQ → consumer → DB；client 轮询 order-query
- 边界：库存服务为外部依赖，经 inventory-client 封装调用

## 关键设计点
<!-- 列出重大技术取舍及理由；重大取舍另起 ADR。 -->
- <取舍一>（重大取舍 → ../../../decisions/）
  例：幂等用 idempotency_key + 唯一索引而非分布式锁——更简单、无额外组件（详见 decisions/00NN-*.md）
- <取舍二>
  例：结果获取用客户端轮询而非长连接推送——首期实现成本低

## 接口
<!-- 总体涉及哪些接口，详细契约见下方链接，避免在此重复。 -->
- 涉及接口见 ../develop/api-spec/
  例：新增 `POST /orders`（异步下单）、`GET /orders/{id}`（结果查询）

## 风险与依赖
<!-- 设计层面的技术风险与外部依赖（属设计知识，非评审结论）。 -->
<...>
例：依赖库存服务可用性；MQ 积压时下单结果延迟——需配超时与降级提示。
