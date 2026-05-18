# 领域模型

## 限界上下文

| 上下文 | 类型 | 聚合根 | 说明 |
|---|---|---|---|
| Candidate | 核心域 | Candidate | 候选人主体、画像、黑名单 |
| Job | 支撑域 | Job | 岗位、JD、要求 |
| RecruitFlow | 核心域 | Journey | 招聘旅程状态机(Temporal) |
| Conversation | 核心域 | Conversation | 对话、消息、意图 |
| Review | 支撑域 | ReviewTask | 人工审核任务 |
| EducationCheck | 支撑域 | CheckTask | 学历核验 |
| AgentRun | AI 中台 | AgentRun | Agent 运行记录(可观测) |
| IAM | 通用域 | User / Tenant / Role | 身份与权限 |
| Audit | 通用域 | AuditLog | 审计 |

## 聚合根

### Candidate
```
Candidate
  ├── id: CandidateId
  ├── tenant_id: TenantId
  ├── phone_hash, email_hash
  ├── name (encrypted)
  ├── birth_date_hash
  ├── status: Stage
  ├── source: ImportSource
  ├── consent: Consent
  ├── blacklist: bool
  ├── profile: CandidateProfile (子实体)
  └── resumes: list[Resume]
```

### Journey(Temporal Workflow 状态)
```
Journey
  ├── id (= candidate_id + job_id)
  ├── candidate_id, job_id, tenant_id
  ├── current_stage: Stage
  ├── stage_history: list[StageTransition]
  └── pending_tasks: list[TaskRef]
```

### Conversation
```
Conversation
  ├── id, candidate_id, job_id, tenant_id
  ├── channel: feishu | email | platform
  ├── messages: list[Message]
  └── last_intent: Intent | None
```

## 状态机

```
imported
  → screening (auto)
  → screen_passed | screen_rejected | manual_required
screen_passed
  → greeting_pending
  → (HR approve) → greeted
  → (response) → replied
replied
  → followup_pending
  → followuped
  → interested
interested
  → interview_scheduled
  → interviewed
  → offered
  → onboarded
任意阶段
  → manual_required
  → blacklisted
  → rejected
```

每个迁移都是 Temporal Activity,可审计、可重试、可补偿。

## 事件目录

```python
# 候选人
CandidateImported(candidate_id, source, tenant_id, occurred_at)
CandidateBlacklisted(candidate_id, reason)
CandidateProfileUpdated(candidate_id, fields_changed)

# 岗位
JobPublished(job_id)
JobClosed(job_id)

# 招聘流程
JourneyStageChanged(journey_id, from_stage, to_stage, trigger)
JourneyTaskScheduled(journey_id, task_type, scheduled_at)

# 对话
MessageReceived(message_id, candidate_id, channel)
IntentClassified(message_id, intent, confidence)
ReplyDrafted(message_id, draft_count)
ReplySent(message_id, reply_id)

# 审核
ReviewTaskCreated(task_id, type, target_id, due_at)
ReviewSubmitted(task_id, reviewer_id, decision)

# 学历核验
EducationCheckCreated(check_id, candidate_id)
EducationOCRCompleted(check_id)
EducationVerified(check_id, verdict)

# Agent
AgentRunStarted(run_id, agent, input_id)
AgentRunFinished(run_id, output_summary)
AgentRunFailed(run_id, error)
```

## 跨服务关系

- **强依赖**(同步 HTTP):BFF → 业务服务、agent-orchestration → llm-gateway / memory-svc
- **弱依赖**(事件):业务服务 → audit-svc / 数据中台
- **编排依赖**:recruit-flow-svc 是唯一允许调用多个业务服务的协调者

## PII 字段

| 字段 | 处理 |
|---|---|
| phone | 加密存储,hash 索引 |
| email | 加密存储,hash 索引 |
| name | 加密存储 |
| id_card | 加密存储,**默认不收集** |
| birth_date | 加密 + hash(用于去重) |
| resume_pdf | OSS 加密 + 链接签名(15min 过期) |
