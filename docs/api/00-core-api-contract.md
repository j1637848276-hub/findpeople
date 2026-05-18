# 核心 API 契约草案

> MVP 阶段先定义资源和行为边界,不追求完整 OpenAPI。正式开发某模块前,再把对应接口细化为 OpenAPI + DTO + 错误码。

## 1. 通用约定

- Base path:`/api/v1`
- 鉴权:`Authorization: Bearer <token>`
- 租户:`X-Tenant-Id` MVP 保留,单租户也必传默认值。
- 幂等:`Idempotency-Key` 用于导入、创建任务、发送消息。
- 响应错误格式:

```json
{
  "error": {
    "code": "VALIDATION_FAILED",
    "message": "字段不合法",
    "details": {}
  }
}
```

## 2. 候选人

| Method | Path | 说明 |
|---|---|---|
| POST | `/candidates/import` | 导入 Excel/飞书表格/PDF 简历 |
| GET | `/candidates` | 候选人列表,支持岗位、阶段、来源、评分筛选 |
| GET | `/candidates/{candidate_id}` | 候选人详情 |
| PATCH | `/candidates/{candidate_id}` | 更新候选人基础信息 |
| POST | `/candidates/{candidate_id}/blacklist` | 加入黑名单 |
| POST | `/candidates/{candidate_id}/merge` | 合并重复候选人 |

导入返回:

```json
{
  "import_id": "imp_001",
  "accepted_count": 100,
  "duplicate_count": 3,
  "failed_count": 1
}
```

## 3. 岗位

| Method | Path | 说明 |
|---|---|---|
| POST | `/jobs` | 创建岗位 |
| GET | `/jobs` | 岗位列表 |
| GET | `/jobs/{job_id}` | 岗位详情 |
| PATCH | `/jobs/{job_id}` | 更新 JD、规则、话术 |
| POST | `/jobs/{job_id}/screening-rules` | 设置筛选规则 |

筛选规则至少包含:

```json
{
  "must_have": ["全日制大专及以上"],
  "nice_to_have": ["教育行业经验"],
  "reject_if": ["无销售/服务沟通经验"],
  "manual_if": ["经历断档超过 12 个月"]
}
```

## 4. 简历与筛选

| Method | Path | 说明 |
|---|---|---|
| POST | `/resumes/upload` | 上传简历文件 |
| POST | `/screening/run` | 对候选人执行筛选 |
| GET | `/screening/results` | 查询筛选结果 |
| POST | `/screening/results/{result_id}/override` | HR 覆盖 AI 决策 |

筛选结果:

```json
{
  "candidate_id": "cand_001",
  "job_id": "job_001",
  "score": 82,
  "decision": "recommend",
  "matched_points": ["有班主任经验"],
  "risk_points": ["稳定性需确认"],
  "manual_required_reason": null
}
```

## 5. 审核任务

| Method | Path | 说明 |
|---|---|---|
| GET | `/review-tasks` | 审核任务列表 |
| GET | `/review-tasks/{task_id}` | 任务详情 |
| POST | `/review-tasks/{task_id}/claim` | 领取任务 |
| POST | `/review-tasks/{task_id}/approve` | 审核通过 |
| POST | `/review-tasks/{task_id}/reject` | 拒绝 |
| POST | `/review-tasks/{task_id}/edit-and-approve` | 编辑后通过 |

任务类型:

```text
screening_decision
reply_draft
education_verdict
manual_handoff
```

## 6. 对话与回复助手

| Method | Path | 说明 |
|---|---|---|
| POST | `/conversations` | 创建会话 |
| POST | `/conversations/{conversation_id}/messages` | 追加消息 |
| POST | `/messages/{message_id}/classify-intent` | 意图分类 |
| POST | `/messages/{message_id}/draft-replies` | 生成 A/B 回复 |
| POST | `/messages/{message_id}/send` | 审核后发送 |

回复草稿输出:

```json
{
  "intent": "ask_salary",
  "confidence": 0.86,
  "drafts": [
    {"label": "A", "text": "您好...", "tone": "warm"},
    {"label": "B", "text": "您好...", "tone": "concise"}
  ],
  "guardrail": {
    "status": "pass",
    "warnings": []
  }
}
```

## 7. 学历核验

| Method | Path | 说明 |
|---|---|---|
| POST | `/education-checks` | 创建核验任务 |
| GET | `/education-checks` | 列表 |
| GET | `/education-checks/{check_id}` | 详情 |
| POST | `/education-checks/{check_id}/run` | 执行 OCR + 判定 |
| POST | `/education-checks/{check_id}/override` | HR 人工覆盖 |

核验结论:

```text
pass
pass_need_more_evidence
student_record_only
fail
manual_required
```

## 8. 审计

| Method | Path | 说明 |
|---|---|---|
| GET | `/audit-logs` | 按对象、用户、时间查询 |
| GET | `/agent-runs/{run_id}` | 查看 AI 调用输入摘要与输出 |

所有以下动作必须写审计:

- 候选人导入、合并、拉黑。
- AI 筛选结果生成与人工覆盖。
- 回复草稿生成、编辑、发送。
- 学历核验结论与人工覆盖。
- 配置变更、禁用词变更、岗位规则变更。
