# [S0-T02] CI/CD 流水线

## Context
没有自动化质量门禁,后续所有 task 的 PR 都不可信。S0 必须做。

## Inputs
- S0-T01
- Playbook 00、04

## Deliverables
- `.github/workflows/ci.yml`:
  - 触发:PR + push to main
  - jobs:`lint` / `test-python` / `test-node` / `build` / `docker`
  - 矩阵:Python 3.12,Node 20
  - 缓存:uv、pnpm、turbo
- `.github/workflows/release.yml`:
  - tag 触发,构建多服务 docker 镜像并推送阿里云 ACR
- `.github/PULL_REQUEST_TEMPLATE.md`:复用 `04-pr-checklist.md` 模板
- `.github/CODEOWNERS`:占位
- `scripts/ci/lint.sh`:聚合 ruff + eslint + mypy + tsc
- `scripts/ci/test.sh`:聚合 pytest + vitest

## Acceptance Criteria
- 在仓库提一个空 PR,流水线全绿
- `lint.sh` / `test.sh` 在本地可运行
- ACR 推送步骤要么连通(用机密),要么用 `--dry-run` 占位

## Non-Goals
- 不做正式 release（GA 阶段再做）
- 不做云效 Flow（后续 S11 接入）

## References
- Playbook 04

## Risks / Notes
- ACR 凭据走 GitHub Secrets,不要落库
- Windows runner 不必要;Linux runner 即可
