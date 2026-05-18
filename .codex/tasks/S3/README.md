# S3 — 招聘回复助手(W6-W7)

> MVP 三大场景之二。从候选人消息进来到 HR 审核发送的全链路。

## 任务列表

### S3-T01 conversation-svc 骨架
- 实体:`Conversation`、`Message`、`Channel`(feishu / email / platform / manual)
- REST:CRUD + 消息追加 + 按候选人查会话
- 事件:`MessageReceived`、`MessageSent`、`ConversationCreated`
- alembic + 单测
- 验收:能记录候选人多渠道消息,统一 thread_id

### S3-T02 飞书 webhook + feishu-mcp 接入
- `mcp-servers/feishu-mcp/`:工具 `send_text`、`send_card`、`get_user`、`upload_file`
- 飞书机器人 webhook → conversation-svc → 触发 IntentClassifyAgent
- 飞书事件签名校验 + 重试幂等
- 验收:在飞书回复消息后,系统 5s 内进入意图分类

### S3-T03 IntentClassifyAgent
- 意图类目:greeting / interested / not_interested / ask_salary / ask_location / ask_company / ask_role / ask_interview / busy / unsubscribe / complain / spam / other(13 类)
- LangGraph,LLM 调 Qwen-turbo,Instructor 输出 `{intent, confidence, entities}`
- 评估集 >= 200 条标注样本,F1 >= 0.80

### S3-T04 ReplyDraftAgent — A/B 双版本草稿
- 输入:意图、候选人 profile、Episodic、岗位 JD、知识库 RAG
- 输出 schema:`{ drafts: [DraftA, DraftB], rationale, citations }`
- 必经 Guardrail
- 默认 `auto_send=false`,产出 ReviewTask
- prompt:`packages/prompts/reply-draft/2026.05.0.md`
- 评估集 >= 100 对,人工评分 >= 4/5

### S3-T05 review-svc — 审核任务中台
- 实体:`ReviewTask`(类型:reply_draft / education_verdict / manual_handoff)
- 状态:pending / approved / rejected / canceled / expired
- SLA + 优先级 + 分配规则(轮询 + 候选人粘性 HR)
- REST:列表 / 领取 / 提交 / 拒绝 / 转派
- 事件:`ReviewTaskCreated`、`ReviewSubmitted`

### S3-T06 hr-console 双栏审核台
- 路由:`/inbox`
- 左栏:待审核任务列表(SLA 倒计时 + 优先级)
- 右栏:任务详情 + 候选人上下文(对话历史 + 画像 + 评分)
- 双 Draft Diff 视图,A/B 选择 + 编辑 + 发送
- 拒绝时枚举原因(措辞 / 信息错误 / 时机 / 其它 + 自由文本)
- E2E:进站 → 领取 → 编辑 → 发送 → 审计完整

### S3-T07 notify-mcp — 实际发送
- `mcp-servers/notify-mcp/`:统一发送层
- 工具:`send_feishu_text/card`、`send_email`、`send_sms`(阿里云短信)
- 频控:per-tenant + per-candidate(默认 24h 内 ≤ 3 次,可调)
- 黑名单/同意检查在发送前必走
- 失败重试 3 次 + DLQ

### S3-T08 procedural memory 反馈管线
- ReviewSubmitted 事件 → 写入 strategies(template + scope + outcome=accepted/edited/rejected)
- 候选人后续是否回复 → 更新 metrics
- ReplyDraftAgent 调用时召回 top-K 高 reply_rate 模板作为 few-shot
