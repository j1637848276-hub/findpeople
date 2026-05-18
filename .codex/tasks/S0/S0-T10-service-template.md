# [S0-T10] 服务模板生成器

## Context
统一服务结构,降低新建服务的成本与不一致风险。

## Inputs
- S0-T01、S0-T04、S0-T08、S0-T09

## Deliverables
- `scripts/new-service.sh`:
  - 用法:`./scripts/new-service.sh candidate`(=> `services/candidate-svc`)
  - 拷贝模板 + 替换占位符(`__SVC__`、`__svc_pkg__`)
- `scripts/templates/service/`:Python FastAPI 服务模板,包含:
  ```
  src/__svc_pkg__/
    api/
      __init__.py
      health.py        # /healthz /readyz
    domain/
      __init__.py
    application/
      __init__.py
    infrastructure/
      __init__.py
      mq.py            # RocketMQ producer/consumer 封装
      repo.py          # SQLAlchemy 仓储基类
    schemas/
      __init__.py
    config.py          # pydantic-settings,从 env 读
    main.py            # FastAPI app 工厂,接 OTel + logging + middleware
  tests/
    unit/test_health.py
    integration/conftest.py
  alembic.ini
  alembic/env.py
  Dockerfile           # 多阶段 + uv
  pyproject.toml
  openapi.yaml         # 占位
  README.md
  Helm: infra/helm/__SVC__-svc/  (复用 _template)
  ```
- `scripts/templates/mcp/`:MCP server 模板(Python,基于 `mcp` SDK)

## Acceptance Criteria
```bash
./scripts/new-service.sh demo
cd services/demo-svc
uv sync
pytest                  # 通过
uvicorn demo_svc.main:app
curl localhost:8000/healthz   # {"status":"ok"}
```

## Non-Goals
- 不实现服务级业务逻辑

## References
- Playbook 00、02

## Risks / Notes
- 模板里所有 LLM 调用必须经 `services/_shared/llm/client.py`,不允许直接 `openai.OpenAI()`
- 所有 DB 访问经仓储,不在 router 直接 SQL
