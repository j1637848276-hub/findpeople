# MVP 收敛架构

> 本文不是推翻 `00-overview.md` 的企业级终局架构,而是定义 6 周 PoC/MVP 的可执行版本。目标是先跑通招聘业务闭环,再按真实客户压力逐步演进到微服务、Temporal、RocketMQ、ACK 等完整形态。

## 1. 收敛原则

1. 业务状态优先于 Agent 框架。候选人、岗位、审核、消息、学历核验必须先能稳定落库。
2. Agent 默认产出"建议",关键动作默认进入人工审核。
3. 平台触达优先飞书、邮件、ATS/API;默认不做 Boss/智联自动化。
4. MVP 不为未来复杂度预付过多成本。先模块化单体,后拆服务。
5. 每个模块开始开发前单独确认业务逻辑,避免把招聘经验硬编码成猜测。

## 2. MVP 架构图

```mermaid
flowchart TD
    HR["HR Console<br/>Next.js + Ant Design"] --> API["Backend API<br/>FastAPI 模块化单体"]
    API --> DB["PostgreSQL<br/>业务表 + pgvector"]
    API --> Redis["Redis<br/>队列/缓存/限频"]
    API --> File["MinIO/OSS<br/>简历与学历附件"]
    API --> Worker["Agent Worker<br/>LangGraph or Dify Adapter"]
    Worker --> LLM["LiteLLM<br/>Qwen/DeepSeek/OpenAI 可切换"]
    Worker --> OCR["OCR<br/>PaddleOCR/云 OCR"]
    Worker --> DB
    API --> Feishu["Feishu API<br/>表格/通知/审核提醒"]
    API --> Mail["Email<br/>SMTP/IMAP"]
    API --> Audit["Audit Log<br/>写操作与 AI 决策记录"]
```

## 3. MVP 组件

| 组件 | MVP 选择 | 说明 |
|---|---|---|
| 前端 | Next.js + Ant Design | HR 工作台、候选人列表、审核台、学历核验页 |
| 后端 | FastAPI 模块化单体 | `candidate`、`job`、`review`、`conversation`、`education_check` 模块先在一个服务内 |
| Agent | Agent Worker | 独立进程消费任务,封装简历筛选、回复生成、学历核验 |
| Agent 编排 | LangGraph 或 Dify Adapter 二选一 | 不同时引入两套编排;PoC 可先 Dify,工程化可先 LangGraph |
| 模型网关 | LiteLLM | 统一模型调用、成本记录、模型切换 |
| 数据库 | PostgreSQL + pgvector | 一份库承载事务、JSON、向量检索 |
| 队列 | Redis Queue / Celery / RQ | MVP 用轻队列;RocketMQ 延后 |
| 文件 | MinIO 本地 / OSS 生产 | 兼容 S3 API |
| OCR | PaddleOCR + 云 OCR 兜底 | 学历核验和简历图片解析 |
| 可观测 | 结构化日志 + 可选 Langfuse | 先保证 Agent run 可追踪,完整 ARMS/SLS 延后 |

## 4. 暂缓引入

| 终局能力 | MVP 处理 |
|---|---|
| 15+ 微服务 | 先模块化单体,保留模块边界 |
| Temporal | 先数据库状态机 + 任务表;跨周长流程稳定后迁移 |
| RocketMQ | 先 Redis 队列;有多服务事件一致性需求再引入 |
| MCP 全量工具层 | 先做普通适配器;接口稳定后包装为 MCP server |
| ACK + MSE + Nacos | PoC 用 Docker Compose;客户生产再 Helm/K8s |
| OpenSearch | 先 pgvector;数据量和检索复杂度上来再拆 |
| 多租户 RLS | 表结构保留 `tenant_id`;MVP 单租户/轻多租户先由应用层校验 + 数据库约束兜底 |

## 5. 模块边界

```text
services/api/
  modules/
    candidates/
    jobs/
    resumes/
    conversations/
    reviews/
    education_checks/
    audits/
    integrations/

services/agent-worker/
  agents/
    resume_parser/
    resume_screening/
    intent_classifier/
    reply_draft/
    education_verify/
  prompts/
  evals/
```

每个模块必须有清晰的输入、输出、状态迁移和审计记录。后续拆微服务时,优先拆边界稳定、负载独立的模块:Agent Worker、文件/OCR、conversation、review。

## 6. 演进路线

1. PoC:模块化单体 + Agent Worker + PostgreSQL + Redis。
2. 首个客户内测:补权限、审计、配置台、飞书/邮件双通道。
3. 流程变长后:引入 Temporal 管 Journey。
4. 多服务协作增多后:引入 RocketMQ 和 MCP 工具层。
5. 多客户交付后:引入 RLS、多租户配额、Helm 私有化包。

## 7. 关键约束

- AI 不直接发送消息;发送前必须经过审核任务或显式配置的安全策略。
- 所有 AI 输出必须保存输入摘要、prompt 版本、模型、输出、人工采纳结果。
- 简历、对话、学历材料默认视为 PII,文件访问使用短期签名 URL。
- 对 Boss/智联等招聘平台不做默认自动化;任何 RPA 适配必须单独签授权与风险条款。
