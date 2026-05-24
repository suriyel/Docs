---
title: submissions v2 调用示例
tags: [api, example]
status: stable
since: v2.0
updated: 2026-05-24
---

# submissions v2 调用示例

> 当前生效版本，新接入用本版。覆盖创建/查询/审批/驳回/撤回全流程。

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
  "status": "SUBMITTED",
  "submitter": "u_zhangsan",
  "reviewers": ["u_lisi", "u_wangwu"],
  "review_records": [],
  "published_version": null,
  "created_at": "2026-05-24T08:12:00Z",
  "updated_at": "2026-05-24T08:12:00Z"
}
```

## 场景二：查询提交单详情（含审批记录与基线版本号）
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
  "status": "UNDER_REVIEW",
  "submitter": "u_zhangsan",
  "reviewers": ["u_lisi", "u_wangwu"],
  "review_records": [
    { "reviewer": "u_lisi", "action": "APPROVE", "comment": "RF 参数合理，准予通过", "reviewed_at": "2026-05-24T09:30:00Z" }
  ],
  "published_version": null,
  "created_at": "2026-05-24T08:12:00Z",
  "updated_at": "2026-05-24T09:30:00Z"
}
```

## 场景三：游标分页查询提交单列表（cursor 分页）
请求：
```
curl "https://api.internal.rannet/planning/submissions/submissions?limit=20&status=SUBMITTED&project_id=proj_000123" \
  -H "Authorization: Bearer eyJhbGci..."
```
响应：
```
200 OK
{
  "items": [
    { "submission_id": "sub_000777", "project_id": "proj_000123", "title": "深圳南山外场试点-初版规划提交", "status": "SUBMITTED", "submitter": "u_zhangsan", "reviewers": ["u_lisi", "u_wangwu"], "review_records": [], "published_version": null, "created_at": "2026-05-24T08:12:00Z", "updated_at": "2026-05-24T08:12:00Z" }
  ],
  "next_cursor": "eyJvZmZzZXQiOjIwfQ=="
}
```
翻下一页：
```
curl "https://api.internal.rannet/planning/submissions/submissions?limit=20&cursor=eyJvZmZzZXQiOjIwfQ==" \
  -H "Authorization: Bearer eyJhbGci..."
```

## 场景四：审批通过（末位通过后冻结基线）
请求：
```
curl -X POST https://api.internal.rannet/planning/submissions/submissions/sub_000777/approve \
  -H "Authorization: Bearer eyJhbGci..." -H "Content-Type: application/json" \
  -d '{ "comment": "邻区与 RF 参数复核无误，准予通过" }'
```
响应：
```
200 OK
{
  "submission_id": "sub_000777",
  "project_id": "proj_000123",
  "title": "深圳南山外场试点-初版规划提交",
  "status": "PUBLISHED",
  "submitter": "u_zhangsan",
  "reviewers": ["u_lisi", "u_wangwu"],
  "review_records": [
    { "reviewer": "u_lisi", "action": "APPROVE", "comment": "RF 参数合理，准予通过", "reviewed_at": "2026-05-24T09:30:00Z" },
    { "reviewer": "u_wangwu", "action": "APPROVE", "comment": "邻区与 RF 参数复核无误，准予通过", "reviewed_at": "2026-05-24T10:05:00Z" }
  ],
  "published_version": "baseline-2026.03-007",
  "created_at": "2026-05-24T08:12:00Z",
  "updated_at": "2026-05-24T10:05:00Z"
}
```
> 末位审批人通过后状态置为 PUBLISHED 并返回 `published_version` 作为冻结基线引用；中途审批人通过则状态为 UNDER_REVIEW。

## 场景五：审批驳回（须带审批意见）
请求：
```
curl -X POST https://api.internal.rannet/planning/submissions/submissions/sub_000777/reject \
  -H "Authorization: Bearer eyJhbGci..." -H "Content-Type: application/json" \
  -d '{ "comment": "邻区漏配，请补充后重新提交" }'
```
响应：
```
200 OK
{
  "submission_id": "sub_000777",
  "project_id": "proj_000123",
  "title": "深圳南山外场试点-初版规划提交",
  "status": "REJECTED",
  "submitter": "u_zhangsan",
  "reviewers": ["u_lisi", "u_wangwu"],
  "review_records": [
    { "reviewer": "u_lisi", "action": "REJECT", "comment": "邻区漏配，请补充后重新提交", "reviewed_at": "2026-05-24T09:40:00Z" }
  ],
  "published_version": null,
  "created_at": "2026-05-24T08:12:00Z",
  "updated_at": "2026-05-24T09:40:00Z"
}
```
> `comment` 必填，缺省返回 422。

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
  "status": "WITHDRAWN",
  "submitter": "u_zhangsan",
  "reviewers": ["u_lisi", "u_wangwu"],
  "review_records": [],
  "published_version": null,
  "created_at": "2026-05-24T08:12:00Z",
  "updated_at": "2026-05-24T11:00:00Z"
}
```
> 仅提交人可撤回；非提交人调用返回 401，已通过/已驳回的提交单返回 409。

## 场景七：批量审批通过
请求：
```
curl -X POST https://api.internal.rannet/planning/submissions/submissions:batchApprove \
  -H "Authorization: Bearer eyJhbGci..." -H "Content-Type: application/json" \
  -d '{ "submission_ids": ["sub_000777", "sub_000778", "sub_000999"], "comment": "季度规划批量通过" }'
```
响应：
```
200 OK
{
  "approved": ["sub_000777", "sub_000778"],
  "skipped": [
    { "submission_id": "sub_000778", "reason": "" }
  ],
  "not_found": ["sub_000999"]
}
```
> 注：实际响应中已通过的进入 `approved`，状态不允许的进入 `skipped`（附原因），不存在的进入 `not_found`。

## 错误处理
常见错误码与含义：
- 400 INVALID_PARAM：必填字段缺失或 `status` 取值非法
- 401 UNAUTHORIZED：token 无效/过期，或非指定审批人/非提交人
- 404 NOT_FOUND：提交单或引用的规划工程不存在
- 409 CONFLICT：当前状态不允许该操作（如对 PUBLISHED/REJECTED 的提交单再次审批，或同一工程已有未结束的提交单）
- 422 UNPROCESSABLE_ENTITY：业务校验失败（如驳回未填 `comment`、工程内容未通过提交校验）

```
409 Conflict
{ "code": "CONFLICT", "message": "submission sub_000777 is PUBLISHED and cannot be approved again" }
```
```
422 Unprocessable Entity
{ "code": "UNPROCESSABLE_ENTITY", "message": "field comment is required when rejecting" }
```
