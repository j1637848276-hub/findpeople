# [S0-T09] 共享包脚手架

## Context
跨服务共享的领域事件、proto、SDK、UI 组件需要在 `packages/` 下统一管理,避免拷贝代码。

## Inputs
- S0-T01
- Playbook 00、01、02

## Deliverables
- `packages/domain-events/`:
  - `pyproject.toml`:Python 包,uv workspace 成员
  - `src/domain_events/__init__.py`:导出所有事件
  - `src/domain_events/base.py`:`DomainEvent` 基类(id, occurred_at, tenant_id, source_service, version)
  - `src/domain_events/candidate.py`:`CandidateImported`、`CandidateBlacklisted`、`CandidateProfileUpdated`
  - `src/domain_events/job.py`、`conversation.py`、`recruit_flow.py`、`review.py`、`education.py`、`agent.py`
  - 全部 Pydantic v2,带 `event_type` 字面量
- `packages/proto/`:OpenAPI 入口与 buf 配置占位
- `packages/sdk/`:
  - `package.json`:TS 包,导出生成的 client(占位)
  - `pyproject.toml`:Python 包,导出生成的 async client(占位)
  - `scripts/gen.sh`:从各服务 openapi.yaml 自动生成 client(占位实现)
- `packages/ui/`:
  - `package.json`:React 共享组件
  - `src/index.ts`:占位导出
- `packages/prompts/`:
  - `README.md`:说明文件结构与版本规则(参考 Playbook 03)
  - `_template.md`:prompt 模板

## Acceptance Criteria
```bash
uv sync               # workspace 识别 domain-events、sdk
pnpm install          # 识别 ui、sdk
python -c "from domain_events import CandidateImported; print(CandidateImported.__fields__.keys())"
```

## Non-Goals
- 不实现完整 client 自动生成(S1 候选人中台 task 中接入)

## References
- Playbook 01

## Risks / Notes
- 事件 schema 一旦发布禁止破坏性修改;新版本必须新增字段或新 event_type
