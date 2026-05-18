# Recruit Agent — 企业级 AI 招聘 Agent 平台

> 大中台、小前台。业务状态机为主,AI Agent 为执行器,人工审核为最后兜底。

## 目标

帮助企业提升候选人筛选、沟通、核验、约面的效率,并在关键节点保留人工确认和合规审计。

## 核心能力

- 候选人/岗位/对话/审核中台
- AI 招聘助手:简历筛选、邀约生成、复聊跟进、智能回复、学历核验
- 风控与合规:黑名单、频控、PIPL 同意、内容安全
- 多平台触达:ATS / 飞书 / 邮件 / 短信(MCP 协议)
- HR 工作台 + 招聘漏斗看板

## 终局技术栈

- 编排:LangGraph + Temporal
- 模型:DashScope(通义)/ DeepSeek / Claude,通过 LiteLLM 网关统一
- 数据:PolarDB-PG(含 pgvector) + OpenSearch + RocketMQ + Tair Redis
- 可观测:Langfuse(LLM) + ARMS + SLS
- 平台:阿里云 ACK + MSE Higress + Nacos
- 应用:Next.js + FastAPI

## 仓库结构

参见 `docs/architecture/03-repo-layout.md`

## 快速开始

```bash
# 准备环境
pnpm i
uv sync

# 起本地依赖
docker compose -f docker-compose.dev.yml up -d

# 起所有服务
pnpm dev
```

## 文档

- [PRD](docs/prd/)
- [架构](docs/architecture/)
- [MVP 收敛架构](docs/architecture/04-mvp-slim-architecture.md)
- [MVP 执行范围](docs/prd/07-mvp-execution-scope.md)
- [核心 API 契约](docs/api/00-core-api-contract.md)
- [初始数据模型](docs/data/00-initial-schema.md)
- [ADR 决策记录](docs/adr/)
- [Runbook](docs/runbook/)
- [Codex Playbooks](.codex/playbooks/)
- [Codex 任务](.codex/tasks/)

## 执行原则

当前文档保留企业级终局蓝图,但首个 PoC/MVP 按"收敛架构"推进:

- 先做招聘业务闭环,再拆微服务。
- 先用模块化单体 + Agent Worker,再引入 Temporal / RocketMQ / 多服务治理。
- 每次开始具体模块前,单独确认该模块的业务规则、状态流、异常处理和验收口径。

## 开发流程

参考 `.codex/playbooks/00-coding-standards.md` 与 `04-pr-checklist.md`。

## License

私有项目,未授权禁止使用。
