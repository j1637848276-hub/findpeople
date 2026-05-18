# Codex Playbook 01 — Domain Glossary(领域术语表)

> Codex 在所有代码、注释、文档中必须使用此处定义的术语,中文 / 英文一一对应。

## 主体

| 中文 | 英文 | 代码标识 | 说明 |
|---|---|---|---|
| 候选人 | Candidate | `Candidate` | 求职者主体 |
| 简历 | Resume | `Resume` | 候选人提交的简历文件与解析结果 |
| 候选人画像 | Candidate Profile | `CandidateProfile` | 从简历与对话抽取的结构化画像 |
| 岗位 | Job | `Job` | 招聘职位 |
| 职位描述 | Job Description | `JobDescription` / JD | 岗位详细要求 |
| 招聘旅程 | Recruit Journey | `Journey` | 候选人在 pipeline 中的生命周期(Temporal workflow) |
| 招聘阶段 | Stage | `Stage` | Journey 中的离散状态 |
| 对话 | Conversation | `Conversation` | 候选人与系统/HR 的一组消息 |
| 消息 | Message | `Message` | 单条消息 |
| 意图 | Intent | `Intent` | 候选人消息分类结果 |
| 草稿 | Draft Reply | `DraftReply` | AI 生成的待审核回复 |
| 审核任务 | Review Task | `ReviewTask` | 等待 HR 审核的任务 |
| 学历核验 | Education Check | `EducationCheck` | 学历真实性核验任务 |
| 黑名单 | Blacklist | `Blacklist` | 不再触达的候选人 |
| 租户 | Tenant | `Tenant` | 企业客户(SaaS 维度) |
| HR 用户 | HR User | `HRUser` | 招聘负责人 |

## 招聘阶段 Stage 枚举

```
imported              简历已导入,未筛选
screening             AI 简历筛选中
screen_passed         简历通过
screen_rejected       简历被拒
greeting_pending      打招呼草稿待审核
greeted               已发送打招呼
replied               候选人已回复
followup_pending      复聊草稿待审核
followuped            已复聊
interested            候选人表达兴趣
interview_scheduled   已约面
interviewed           已面试
offered               已发 offer
onboarded             已入职
rejected              已拒绝
manual_required       需人工处理
blacklisted           已拉黑
```

## Agent 列表

| Agent | 职责 | 输入 | 输出 schema |
|---|---|---|---|
| `ResumeScreeningAgent` | 简历筛选 | JD + Resume | `ResumeScoreResult` |
| `GreetingDraftAgent` | 打招呼生成 | Candidate + Job | `DraftReply` |
| `IntentClassifyAgent` | 意图分类 | 候选人消息 | `IntentResult` |
| `ReplyDraftAgent` | 回复生成 | 消息 + 知识库 + Memory | `DraftReply` x2 |
| `EducationExtractAgent` | 学历字段抽取 | OCR 文本 | `EducationFields` |
| `EducationVerdictAgent` | 学历判定解释 | 抽取结果 + 规则 | `EducationVerdict` |
| `RiskAuditAgent` | 风控审核 | 候选动作 | `RiskDecision` |

## 意图分类(13 类)

```
ASK_SALARY        问薪资
ASK_JOB_CONTENT   问工作内容
ASK_WORK_TIME     问工作时间
ASK_LOCATION      问地点
ASK_OVERTIME      问加班
ASK_GROWTH        问发展
EXPRESS_INTEREST  表达感兴趣
EXPRESS_HESITATE  表达犹豫
DECLINE           明确拒绝
REQUEST_INTERVIEW 要求面试
ASK_RESULT        追问结果
ABUSE             辱骂/投诉
UNKNOWN           AI 无法判断
```

## 决策值

```
recommend / reject / manual          # 简历筛选
auto_send / hr_review / block        # 风控决策
qualified / unqualified / supplement / manual  # 学历核验
```

## 模型任务标签(LLM Gateway 路由)

```
resume_screening
greeting_draft
intent_classify
reply_draft
education_extract
education_verdict
risk_audit
guardrail
embedding
```

## 事件命名

格式:`<Aggregate><Verb>`,过去式。

```
CandidateImported / CandidateBlacklisted / CandidateProfileUpdated
JobPublished / JobClosed
JourneyStageChanged / JourneyTaskScheduled
MessageReceived / IntentClassified / ReplyDrafted / ReplySent
ReviewTaskCreated / ReviewSubmitted / ReviewApproved / ReviewRejected
EducationCheckCreated / EducationOCRCompleted / EducationVerified
AgentRunStarted / AgentRunFinished / AgentRunFailed
```
