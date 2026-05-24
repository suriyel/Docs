---
title: submissions v1 调用示例
tags: [api, example]
status: deprecated
since: v1.0
updated: 2026-05-24
---

# submissions v1 调用示例

> 兼容期版本示例，仅供存量调用方参考；新接入请用 v2。v1 将于 2026-12-01 下线。

## 场景一：基于规划工程创建提交单
请求：
```
curl -X POST https://api.internal.rannet/planning/submissions/submissions \
  -H "Authorization: Bearer eyJhbGci..." -H "Content-Type: application/json" \
  -d '{
        "project_id": "proj_000123",
        "title": "深圳南山外场试点-初版规划提交",
        "remark": "完成 RF 参数与邻区规划，待审批",
        "reviewers": ["u_lisi", "u_wangwu"]
      }'
```
响应：
```
201 Created
{
  "submission_id": "sub_000777",
  "project_id": "proj_000123",
  "title": "深圳南山外场试点-初版规划提交",
  "remark": "完成 RF 参数与邻区规划，待审批",
  "status": "待审批",
  "submitter": "u_zhangsan",
  "reviewers": ["u_lisi", "u_wangwu"],
  "review_records": [],
  "created_at": "2026-05-24T08:12:00Z",
  "updated_at": "2026-05-24T08:12:00Z"
}
```

## 场景二：查询提交单详情（含审批记录）
请求：
```
curl "https://api.internal.rannet/planning/submissions/submissions/sub_000777" \
  -H "Authorization: Bearer eyJhbGci..."
```
响应：
```
200 OK
{
  "submission_id": "sub_000777",
  "project_id": "proj_000123",
  "title": "深圳南山外场试点-初版规划提交",
  "remark": "完成 RF 参数与邻区规划，待审批",
  "status": "审批中",
  "submitter": "u_zhangsan",
  "reviewers": ["u_lisi", "u_wangwu"],
  "review_records": [
    { "reviewer": "u_lisi", "action": "approve", "comment": "RF 参数合理，准予通过", "reviewed_at": "2026-05-24T09:30:00Z" }
  ],
  "created_at": "2026-05-24T08:12:00Z",
  "updated_at": "2026-05-24T09:30:00Z"
}
```

## 场景三：分页查询提交单列表（page/size）
请求：
```
curl "https://api.internal.rannet/planning/submissions/submissions?page=1&size=20&status=待审批&project_id=proj_000123" \
  -H "Authorization: Bearer eyJhbGci..."
```
响应：
```
200 OK
{
  "total": 42,
  "page": 1,
  "size": 20,
  "items": [
    { "submission_id": "sub_000777", "project_id": "proj_000123", "title": "深圳南山外场试点-初版规划提交", "status": "待审批", "submitter": "u_zhangsan", "reviewers": ["u_lisi", "u_wangwu"], "review_records": [], "created_at": "2026-05-24T08:12:00Z", "updated_at": "2026-05-24T08:12:00Z" }
  ]
}
```

## 场景四：审批通过（review，action=approve）
请求：
```
curl -X POST https://api.internal.rannet/planning/submissions/submissions/sub_000777/review \
  -H "Authorization: Bearer eyJhbGci..." -H "Content-Type: application/json" \
  -d '{ "action": "approve", "comment": "邻区与 RF 参数复核无误，准予通过" }'
```
响应：
```
200 OK
{
  "submission_id": "sub_000777",
  "project_id": "proj_000123",
  "title": "深圳南山外场试点-初版规划提交",
  "status": "已通过",
  "submitter": "u_zhangsan",
  "reviewers": ["u_lisi", "u_wangwu"],
  "review_records": [
    { "reviewer": "u_lisi", "action": "approve", "comment": "RF 参数合理，准予通过", "reviewed_at": "2026-05-24T09:30:00Z" },
    { "reviewer": "u_wangwu", "action": "approve", "comment": "邻区与 RF 参数复核无误，准予通过", "reviewed_at": "2026-05-24T10:05:00Z" }
  ],
  "created_at": "2026-05-24T08:12:00Z",
  "updated_at": "2026-05-24T10:05:00Z"
}
```

## 场景五：审批驳回（review，action=reject）
请求：
```
curl -X POST https://api.internal.rannet/planning/submissions/submissions/sub_000777/review \
  -H "Authorization: Bearer eyJhbGci..." -H "Content-Type: application/json" \
  -d '{ "action": "reject", "comment": "邻区漏配，请补充后重新提交" }'
```
响应：
```
200 OK
{
  "submission_id": "sub_000777",
  "project_id": "proj_000123",
  "title": "深圳南山外场试点-初版规划提交",
  "status": "已驳回",
  "submitter": "u_zhangsan",
  "reviewers": ["u_lisi", "u_wangwu"],
  "review_records": [
    { "reviewer": "u_lisi", "action": "reject", "comment": "邻区漏配，请补充后重新提交", "reviewed_at": "2026-05-24T09:40:00Z" }
  ],
  "created_at": "2026-05-24T08:12:00Z",
  "updated_at": "2026-05-24T09:40:00Z"
}
```
> 驳回时 `comment` 必填，缺省返回 422。

## 场景六：提交人撤回
请求：
```
curl -X POST https://api.internal.rannet/planning/submissions/submissions/sub_000777/withdraw \
  -H "Authorization: Bearer eyJhbGci..." -H "Content-Type: application/json" \
  -d '{ "reason": "发现站点高度数据有误，撤回修正" }'
```
响应：
```
200 OK
{
  "submission_id": "sub_000777",
  "project_id": "proj_000123",
  "title": "深圳南山外场试点-初版规划提交",
  "status": "已撤回",
  "submitter": "u_zhangsan",
  "reviewers": ["u_lisi", "u_wangwu"],
  "review_records": [],
  "created_at": "2026-05-24T08:12:00Z",
  "updated_at": "2026-05-24T11:00:00Z"
}
```

## 错误处理
常见错误码：
- 400：参数非法（如 `action` 不在 `approve`/`reject` 中）
- 401：token 无效/过期，或非指定审批人/非提交人
- 404：提交单或引用的规划工程不存在
- 409：当前状态不允许该操作（如对已通过的提交单再次审批，或同一工程已有未结束的提交单）
- 422：业务校验失败（如驳回未填审批意见、工程内容未通过提交校验）

```
409 Conflict
{ "error": "submission already finalized, current status: 已通过" }
```

> 迁移到 v2 的差异（英文状态枚举、cursor 分页、approve/reject 拆分端点、批量审批、published_version 基线）见 ../CHANGELOG.md。
