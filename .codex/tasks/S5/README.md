# S5 — 状态机闭环(Temporal Journey)(W10-W11)

> 把 S2/S3/S4 的能力串成一个候选人 journey,从导入到入职(或拒绝)的完整长流程。

## 任务列表

### S5-T01 CandidateJourney workflow
- `services/recruit-flow-svc/src/recruit_flow_svc/workflows/journey.py`
- Workflow 输入:`candidate_id, job_id, tenant_id`
- 阶段机:imported → screening → screen_passed → greeting_pending → greeted → replied → followup_pending → followuped → interested → interview_scheduled → interviewed → offered → onboarded(任意阶段可 → manual_required / blacklisted / rejected)
- 阶段切换全部走 Activity,事件落 RocketMQ
- Workflow Versioning:用 Patched API,首版打 `v1`

### S5-T02 Activities 集合
- `screen_resume`:调 ResumeScreeningAgent
- `wait_for_hr_decision`:Signal 等待 HR 审核台决定
- `draft_greeting`:调 GreetingDraftAgent + 创建 ReviewTask
- `send_message`:调 notify-mcp
- `wait_for_reply`:对话上下文等待(超时配置 24/48/72h)
- `classify_intent` / `draft_reply` / `verify_education`
- 重试策略:LLM 类 3 次指数退避;notify 类 2 次;DB 类不重试

### S5-T03 Signals
- `hr_approve(reviewed_id)`、`hr_reject(reason)`
- `candidate_replied(message_id)`
- `manual_handoff(reason)`
- 由 conversation-svc / review-svc 触发

### S5-T04 跟进策略
- 24h 未回复 → 第一次跟进(轻提醒)
- 48h 后 → 第二次跟进(简短二次邀请)
- 7 天后 → 关闭进入 cold pool
- 跟进话术走 ReplyDraftAgent + 审核

### S5-T05 hr-console 候选人时间线
- 候选人详情页:journey 时间线(每个阶段时间、触发人、模型版本、prompt 版本)
- 操作:手动推进阶段 / 转人工 / 暂停 journey / 重启 journey

### S5-T06 漏斗看板
- 路由:`/dashboards/funnel`
- 维度:岗位 / HR / 来源
- 指标:每阶段 conversion / 平均停留时长 / 流失原因
- 数据源:领域事件 → 数据中台 ODS(占位实时聚合,正式在 S10)
