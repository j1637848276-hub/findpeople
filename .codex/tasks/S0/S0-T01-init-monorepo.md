# [S0-T01] 初始化 monorepo

## Context
建立 monorepo 基础设施,支持 Python 服务 + Node 应用混合开发。是所有后续工作的基础。

## Inputs
- 无前置依赖
- 参考 `docs/architecture/03-repo-layout.md`
- 参考 `.codex/playbooks/00-coding-standards.md`

## Deliverables
- `package.json`(根):workspace 入口,scripts: `dev` / `build` / `lint` / `test`
- `pnpm-workspace.yaml`:`apps/*`、`mcp-servers/*`、`packages/*`
- `turbo.json`:`build` / `lint` / `test` / `dev` 任务图
- `pyproject.toml`(根):uv workspace,声明 `services/*`、`mcp-servers/*` 中的 Python 包
- `uv.lock`(uv 生成)
- `.python-version`:`3.12`
- `.nvmrc`:`20`
- `.gitignore`:Python + Node + IDE + OS + secrets
- `.editorconfig`:UTF-8、LF、4 空格(Python)/ 2 空格(TS/MD)
- `LICENSE`(私有,占位)
- `.env.example`:罗列后续需要的环境变量(占位)

## Acceptance Criteria
```bash
pnpm install        # 成功,workspace 识别
uv sync             # 成功
pnpm turbo run lint # 即便没源码,任务图正确
node -v             # v20.x
python -V           # 3.12.x
```

## Non-Goals
- 不建任何具体服务(后续 task)
- 不写 Dockerfile

## References
- ADR README
- Playbook 00

## Risks / Notes
- Windows 路径含空格(`d:/JIN HAIMIN/self/recruit-agent/`),pnpm/uv 都要测试通过
- 如果 uv workspace 还不稳定,降级为各服务独立 venv,但保留根 `pyproject.toml` 锁定基础工具版本(ruff、mypy、pytest)
