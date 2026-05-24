---
title: <api> 接口规格（项目期）
phase: develop
project: <YYYYQn-topic-vN.n>
tags: [api, spec]
status: draft
owners: ['@<负责小组>']
updated: <YYYY-MM-DD>
---

# <api> 接口规格（项目期）

> 一句话：本项目新增/变更的接口契约。（填好后删除本引用块）

<!-- 填写说明：
     · 这是「项目期接口规格」；验收稳定后沉淀进 ../../../../apis/<api>/vN/。
     · 可用下方表格描述，或直接放 OpenAPI 文件并在此链接。
     · 视为已定稿契约，记设计/变更，不记评审会议过程。
     · 填写后删除所有 <!-- 指引 -->、<...> 占位与「例：」示例行。 -->

## 接口清单
| 方法 | 路径 | 用途 |
|---|---|---|
| POST | /orders | 异步下单，返回 pending 订单号 |
| GET | /orders/{id} | 查询下单结果 |

## 详情
<!-- 每个接口：入参 / 出参 / 错误码；或链接 OpenAPI 文件。 -->
<...>
例：`POST /orders`
- 入参(body)：`{ user_id, items:[{sku,qty}], idempotency_key }`
- 出参：`202 { order_id, status:"pending" }`
- 错误码：`400` 参数非法；`409` 幂等键重复；`429` 限流

## 设计 / 变更记录
<!-- 关键设计取舍与版本内变更（重大变更同时记 ../../../../decisions/）。 -->
- <设计点 / 变更：原因>
  例：幂等键放 body 而非 header——便于网关无感重试；详见 decisions/00NN-*.md
