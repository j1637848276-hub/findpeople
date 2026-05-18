# [S0-T11] 本地开发环境

## Context
开发者一条命令把所有依赖起来,降低上手成本。

## Inputs
- S0-T04、S0-T05、S0-T06、S0-T07

## Deliverables
- `docker-compose.dev.yml`,服务清单:
  - `postgres`(pgvector 镜像,端口 5432)
  - `redis`(7,端口 6379)
  - `rocketmq`(namesrv + broker,端口 9876)
  - `temporal`(auto-setup,端口 7233)
  - `temporal-ui`(端口 8233)
  - `litellm`(端口 4000,挂载 `platform/litellm-config/`)
  - `langfuse`(端口 3000)
  - `langfuse-postgres`
  - `minio`(端口 9000/9001,模拟 OSS)
  - `otel-collector`(本地 stub)
  - `tempo`(本地 trace 后端)
  - `loki` + `grafana`(本地日志)
- `.env.dev.example`:本地开发用环境变量
- `scripts/dev/up.sh`、`down.sh`、`reset.sh`(reset 清理 volume)
- `scripts/dev/seed.py`:种 1 个租户 + 1 个 HR 用户 + 5 个示例候选人
- `docs/runbook/local-dev.md`:Windows / WSL / macOS 上手步骤

## Acceptance Criteria
```bash
cp .env.dev.example .env.dev
./scripts/dev/up.sh
docker compose ps         # 全部 Up (healthy)
./scripts/dev/seed.py     # 种子数据成功
curl localhost:4000/health
curl localhost:3000       # Langfuse UI
curl localhost:8233       # Temporal UI
```

## Non-Goals
- 不替代生产部署
- 不做 hot reload(各服务自己处理)

## References
- 上述各 task

## Risks / Notes
- Windows 上路径含空格,docker-compose 用 `${PWD}` 时需引号
- 内存占用预估 8G,文档里写明
