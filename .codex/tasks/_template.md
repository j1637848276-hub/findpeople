# [Sx-Tyy] Task Title

## Context
背景与动机(2-5 句)。说明在系统中的位置,为什么现在做。

## Inputs
- 依赖前置 task(列 ID)
- 依赖文档(playbook、ADR、PRD)
- 依赖外部资源

## Deliverables
明确文件路径与内容要点:
- `path/to/file.py`: 包含 X / Y / Z
- `path/to/another.yaml`: 配置 ...

## Acceptance Criteria
可执行的验收命令:
```bash
pnpm test --filter <pkg>
pytest services/<svc>/tests
curl ...
```
预期输出 / 状态码 / 关键日志特征。

## Non-Goals
明确不做什么(避免 scope creep)。

## References
- ADR-xxxx
- 外部链接

## Risks / Notes
潜在风险、注意事项。
