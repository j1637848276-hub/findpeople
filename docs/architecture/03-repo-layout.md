# 仓库布局

```
recruit-agent/
├── apps/
│   ├── hr-console/          # Next.js 15 + Ant Design Pro
│   └── admin-portal/        # 管理后台
├── services/                # FastAPI 微服务
│   ├── candidate-svc/
│   ├── job-svc/
│   ├── conversation-svc/
│   ├── recruit-flow-svc/    # Temporal worker
│   ├── review-svc/
│   ├── education-check-svc/
│   ├── agent-orchestration/ # LangGraph
│   ├── llm-gateway/         # LiteLLM 配置 + 适配
│   ├── memory-svc/
│   ├── rag-svc/
│   ├── guardrail-svc/
│   ├── eval-svc/
│   ├── iam-svc/
│   ├── audit-svc/
│   ├── notification-svc/
│   ├── file-svc/
│   └── bff/                 # hr-bff
├── mcp-servers/
│   ├── feishu-mcp/
│   ├── ats-mcp/
│   ├── ocr-mcp/
│   ├── boss-mcp/            # 慎重,默认禁用
│   └── notify-mcp/
├── packages/                # 共享
│   ├── domain-events/       # 领域事件定义(pydantic)
│   ├── proto/               # OpenAPI / proto
│   ├── ui/                  # React 共享组件
│   ├── prompts/             # Prompt 文件
│   └── sdk/                 # 自动生成 client
├── infra/
│   ├── helm/
│   ├── terraform/           # 阿里云资源
│   └── temporal/
├── platform/
│   ├── langfuse/            # docker-compose / helm
│   └── litellm-config/
├── docs/
│   ├── architecture/
│   ├── prd/
│   ├── adr/
│   └── runbook/
├── tests/
│   ├── e2e/                 # Playwright
│   └── eval-datasets/       # Agent 回归数据
├── scripts/
├── .codex/
│   ├── playbooks/
│   └── tasks/
├── docker-compose.dev.yml
├── pnpm-workspace.yaml
├── turbo.json
├── pyproject.toml           # uv workspace
└── README.md
```

## 服务模板

每个 FastAPI 服务:
```
services/<svc>/
├── src/<svc>/
│   ├── api/                 # router
│   ├── domain/              # 聚合根 + 值对象
│   ├── application/         # use case
│   ├── infrastructure/      # repo, mq, http client
│   ├── schemas/             # DTO
│   ├── config.py
│   └── main.py
├── tests/
│   ├── unit/
│   └── integration/
├── alembic/
├── openapi.yaml
├── Dockerfile
├── pyproject.toml
└── README.md
```

## 命名约定

- 服务目录:`<domain>-svc`
- Python 包:`<domain>_svc`(下划线)
- Helm chart:`recruit-agent-<svc>`
- Docker image:`registry.cn-hangzhou.aliyuncs.com/recruit-agent/<svc>:<sha>`
