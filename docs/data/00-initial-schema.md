# 初始数据模型

> 本文定义 MVP 首批表结构边界。字段不是最终 DDL,正式开发时需要落为 migration,并补索引、约束、枚举和测试。

## 1. 设计原则

- 所有业务表保留 `tenant_id`。
- PII 字段明文最小化,可搜索字段使用 hash,展示字段使用加密值。
- AI 输出不能只存在日志里,必须可被业务页面引用和人工覆盖。
- 状态字段要少而稳,复杂历史进入 history/audit 表。

## 2. 核心实体

```mermaid
erDiagram
    tenants ||--o{ users : has
    tenants ||--o{ candidates : owns
    tenants ||--o{ jobs : owns
    candidates ||--o{ resumes : has
    candidates ||--o{ conversations : has
    conversations ||--o{ messages : has
    candidates ||--o{ screening_results : has
    candidates ||--o{ education_checks : has
    candidates ||--o{ review_tasks : has
    jobs ||--o{ screening_results : has
    review_tasks ||--o{ audit_logs : records
    agent_runs ||--o{ review_tasks : creates
```

## 3. 表清单

### tenants

| 字段 | 说明 |
|---|---|
| id | 租户 ID |
| name | 企业名称 |
| status | active / suspended |
| created_at | 创建时间 |

### users

| 字段 | 说明 |
|---|---|
| id | 用户 ID |
| tenant_id | 租户 |
| name | 姓名 |
| email_hash | 邮箱 hash |
| role | admin / recruiter / reviewer |
| status | active / disabled |

### candidates

| 字段 | 说明 |
|---|---|
| id | 候选人 ID |
| tenant_id | 租户 |
| name_enc | 加密姓名 |
| phone_hash | 手机 hash |
| email_hash | 邮箱 hash |
| source | excel / feishu / manual / api |
| stage | 当前招聘阶段 |
| consent_status | unknown / granted / revoked |
| blacklist_status | none / blacklisted |
| owner_user_id | 负责 HR |
| created_at / updated_at | 时间 |

### jobs

| 字段 | 说明 |
|---|---|
| id | 岗位 ID |
| tenant_id | 租户 |
| title | 岗位名称 |
| jd_text | JD 原文 |
| must_have_json | 硬性条件 |
| nice_to_have_json | 加分项 |
| reject_if_json | 淘汰项 |
| manual_if_json | 转人工条件 |
| status | draft / open / closed |

### resumes

| 字段 | 说明 |
|---|---|
| id | 简历 ID |
| tenant_id | 租户 |
| candidate_id | 候选人 |
| file_url | 对象存储路径 |
| file_hash | 文件 hash 去重 |
| parsed_json | 结构化简历 |
| parse_status | pending / parsed / failed |
| embedding_id | 向量引用 |

### screening_results

| 字段 | 说明 |
|---|---|
| id | 筛选结果 ID |
| tenant_id | 租户 |
| candidate_id | 候选人 |
| job_id | 岗位 |
| resume_id | 简历 |
| score | 0-100 |
| decision | recommend / reject / manual |
| matched_points_json | 匹配点 |
| risk_points_json | 风险点 |
| agent_run_id | AI 运行记录 |
| overridden_by | 人工覆盖人 |
| final_decision | 最终决策 |

### conversations

| 字段 | 说明 |
|---|---|
| id | 会话 ID |
| tenant_id | 租户 |
| candidate_id | 候选人 |
| job_id | 岗位 |
| channel | feishu / email / manual / api |
| thread_key | 外部线程 ID |
| last_intent | 最近意图 |
| status | open / paused / closed |

### messages

| 字段 | 说明 |
|---|---|
| id | 消息 ID |
| tenant_id | 租户 |
| conversation_id | 会话 |
| direction | inbound / outbound |
| sender_type | candidate / hr / system |
| text_enc | 加密正文 |
| intent | 分类结果 |
| confidence | 置信度 |
| sent_at | 发送/接收时间 |

### review_tasks

| 字段 | 说明 |
|---|---|
| id | 审核任务 ID |
| tenant_id | 租户 |
| type | screening_decision / reply_draft / education_verdict / manual_handoff |
| target_type | candidate / message / education_check |
| target_id | 目标 ID |
| status | pending / claimed / approved / rejected / expired |
| priority | low / normal / high |
| assignee_id | 审核人 |
| payload_json | 审核上下文 |
| decision_json | 审核结果 |
| due_at | SLA 时间 |

### education_checks

| 字段 | 说明 |
|---|---|
| id | 核验任务 ID |
| tenant_id | 租户 |
| candidate_id | 候选人 |
| source | feishu / manual / api |
| attachment_urls_json | 附件 |
| ocr_text | OCR 文本 |
| extracted_fields_json | 抽取字段 |
| verdict | pass / pass_need_more_evidence / student_record_only / fail / manual_required |
| confidence | 置信度 |
| explanation | 判定说明 |
| status | pending / ocr / verifying / done / manual_required |

### agent_runs

| 字段 | 说明 |
|---|---|
| id | 运行 ID |
| tenant_id | 租户 |
| agent_name | Agent 名称 |
| input_ref | 业务对象引用 |
| input_summary_json | 脱敏输入摘要 |
| model | 模型 |
| prompt_version | Prompt 版本 |
| output_json | 结构化输出 |
| status | success / failed |
| error_message | 错误 |
| token_usage_json | token 与成本 |

### audit_logs

| 字段 | 说明 |
|---|---|
| id | 审计 ID |
| tenant_id | 租户 |
| actor_type | user / system / agent |
| actor_id | 执行人 |
| action | 动作 |
| object_type | 对象类型 |
| object_id | 对象 ID |
| before_json | 修改前 |
| after_json | 修改后 |
| ip | IP |
| created_at | 时间 |

## 4. MVP 状态枚举

候选人阶段:

```text
imported
screening
screen_passed
screen_rejected
greeting_pending
greeted
replied
followup_pending
interested
interview_scheduled
manual_required
blacklisted
rejected
```

消息意图:

```text
greeting
interested
not_interested
ask_salary
ask_location
ask_company
ask_role
ask_interview
busy
unsubscribe
complain
spam
other
```

## 5. 首批索引建议

- `candidates(tenant_id, stage, owner_user_id)`
- `candidates(tenant_id, phone_hash)`
- `resumes(tenant_id, file_hash)`
- `screening_results(tenant_id, job_id, score desc)`
- `review_tasks(tenant_id, status, priority, due_at)`
- `messages(tenant_id, conversation_id, sent_at)`
- `education_checks(tenant_id, status, verdict)`
- `audit_logs(tenant_id, object_type, object_id, created_at desc)`

## 6. 后续细化点

- 字段级加密方案和密钥轮换。
- pgvector embedding 表设计。
- RLS policy 与应用层 tenant guard。
- 审计日志脱敏策略。
- 删除请求与数据保留策略。
