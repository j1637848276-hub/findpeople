# 架构总览

> 大中台、小前台。业务状态机为主,Agent 为执行器。

## 1. 分层架构

```
┌────────────────────────────────────────────────────────┐
│ 前台   HR Console (Next.js) │ Admin Portal │ Open API  │
├────────────────────────────────────────────────────────┤
│ BFF    hr-bff (聚合查询、权限组合)                       │
├────────────────────────────────────────────────────────┤
│ 业务中台                                                 │
│   candidate-svc │ job-svc │ conversation-svc           │
│   recruit-flow-svc (Temporal) │ review-svc             │
│   education-check-svc                                  │
├────────────────────────────────────────────────────────┤
│ AI 中台                                                 │
│   agent-orchestration (LangGraph)                      │
│   llm-gateway (LiteLLM) │ memory-svc │ rag-svc         │
│   prompt-svc │ guardrail-svc │ eval-svc                │
├────────────────────────────────────────────────────────┤
│ 工具层 (MCP Servers)                                     │
│   feishu-mcp │ ats-mcp │ ocr-mcp │ notify-mcp          │
├────────────────────────────────────────────────────────┤
│ 平台服务                                                 │
│   iam-svc │ audit-svc │ notification-svc │ file-svc    │
├────────────────────────────────────────────────────────┤
│ 基础设施 (阿里云)                                         │
│   ACK │ PolarDB-PG │ Tair │ RocketMQ │ OSS │ OpenSearch │
│   MSE Higress/Nacos │ ARMS │ SLS │ DashScope           │
└────────────────────────────────────────────────────────┘
```

## 2. 关键设计决策(摘要)

| 维度 | 选择 | 理由 |
|---|---|---|
| 长流程 | Temporal | 候选人 journey 跨周,SQL 状态机维护成本高 |
| Agent 编排 | LangGraph | 状态化、可恢复、可分支,生态成熟 |
| LLM 网关 | LiteLLM Proxy | OpenAI 兼容,统一路由+成本+回退 |
| 结构化输出 | Instructor + Pydantic | 强 schema,可观测、可重试 |
| Memory | mem0(轻) + 自建 Episodic 表 | MVP 不引入 Zep 减少运维 |
| 向量库 | pgvector(MVP)/ OpenSearch(GA) | 减少基建,后期再分离 |
| 主数据库 | PolarDB-PG | 一份库覆盖事务+向量+JSON |
| 消息总线 | RocketMQ 5 | 顺序+事务+延时,阿里云首选 |
| 工具协议 | MCP | 工具与模型解耦,跨 Agent 复用 |
| 内容安全 | 阿里云内容安全 + LlamaGuard | 双层 |
| 网关 | MSE Higress | 内置 AI 网关能力 |

## 3. 数据流

### 候选人导入到首次回复

```
HR Upload
   ↓ (POST /v1/candidates:import)
candidate-svc
   ↓ (CandidateImported event)
RocketMQ
   ├→ recruit-flow-svc (启动 Journey workflow)
   ├→ rag-svc (建简历向量索引)
   └→ audit-svc (写入审计)
recruit-flow-svc
   ↓ (call) agent-orchestration: ResumeScreeningAgent
   ↓ (call) llm-gateway → DashScope
   ← ResumeScoreResult
   ↓ (持久化、写 review_task 如需要)
   ↓ (signal HR via notify-mcp)
HR 审核台
   ↓ (HRApproved signal)
recruit-flow-svc
   ↓ (call) agent-orchestration: GreetingDraftAgent
   ↓ (review-svc 创建审核任务)
HR 审核 → 通过 → notify-mcp 实际发送
   ↓ (MessageSent event)
conversation-svc 等待回复
   ↓ (候选人回复 webhook → conversation-svc)
   ↓ (MessageReceived event)
agent-orchestration: IntentClassify + ReplyDraft
   → review-svc → HR → 发送
```

## 4. 多租户

- Row-level + `tenant_id` 必填
- 模型配额:per-tenant 在 LiteLLM 配置
- 数据加密:per-tenant 主密钥(KMS)
- 资源隔离:GA 版本支持 namespace 级隔离

## 5. 部署拓扑

- ACK 集群:3 master + 6 worker(8C16G)起步
- 每服务 2 副本起,关键服务(llm-gateway / recruit-flow)3 副本
- Temporal 集群独立 namespace
- Langfuse 自部署在 platform/ namespace

## 6. 灰度与回滚

- 服务级:MSE Higress 流量百分比 + Header 路由
- Prompt 级:Langfuse Prompt 版本灰度
- 模型级:LiteLLM 路由权重
- Workflow 版本:Temporal Versioning(Patched API)
