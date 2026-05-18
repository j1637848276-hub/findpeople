# [S2-T02] prompt-svc + Langfuse Prompt 集成

## Context
Prompt 必须版本化、可灰度、可回滚,且与代码解耦。本任务把 Langfuse Prompt 当主存储,prompt-svc 提供本地代理 + 缓存 + fallback。

## Inputs
- S0-T06、S2-T01
- Playbook 03

## Deliverables
- `services/prompt-svc/`:
  - REST:
    - `GET /v1/prompts/{name}?version=`:返回指定版本(默认 production)
    - `POST /v1/prompts/{name}:render`:body 含变量,服务端渲染 Jinja2
    - `GET /v1/prompts/{name}/versions`:版本列表 + metadata
  - 后端:Langfuse SDK 拉取 + Redis 缓存(5min)+ 本地文件 fallback(`packages/prompts/`)
  - prompt 启动时同步:CI 把 `packages/prompts/**/*.md` push 到 Langfuse(创建/更新)
- `scripts/prompts/sync.py`:CI 用,扫描 packages/prompts → Langfuse
- `scripts/prompts/lint.py`:校验 prompt 文件 frontmatter 完整(agent / version / model_task / schema)
- `.github/workflows/ci.yml` 增加 prompt-lint job
- `services/_shared/prompts/client.py`:Python 客户端,业务侧 `prompts.get(name, version, vars={...})`

## Acceptance Criteria
```bash
# 在 packages/prompts/resume-screening/2026.05.0.md 写一个 prompt
python scripts/prompts/sync.py
# Langfuse 中可见
curl localhost:8004/v1/prompts/resume-screening?version=2026.05.0
# 200 + 内容
pytest services/prompt-svc -q
```

## Non-Goals
- 不做 A/B 实验路由(S8)
- 不做 prompt 编辑 UI(GA)

## References
- Playbook 03

## Risks / Notes
- Langfuse 不可用时必须 fallback 本地文件,业务不阻塞
- 渲染用 Jinja2 时禁用危险特性(no `eval`、no file access)
