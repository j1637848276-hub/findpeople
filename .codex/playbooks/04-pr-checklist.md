# Codex Playbook 04 — PR Checklist

> 每个 task PR 必须自检全部通过。Codex 在 PR 描述里逐项打勾。

## 一、需求与设计

- [ ] PR 关联 task ID(如 `[S0-T05]`)
- [ ] 实现了 task 文件中所有 Deliverables
- [ ] Acceptance Criteria 全部通过(粘贴命令输出)
- [ ] 与领域术语表(`01-domain-glossary.md`)一致
- [ ] 与 API 规范(`02-api-conventions.md`)一致

## 二、代码质量

- [ ] 通过 `ruff check` / `ruff format --check`
- [ ] 通过 `mypy --strict`(Python)/ `tsc --noEmit`(TS)
- [ ] 函数 < 50 行,文件 < 800 行
- [ ] 无深嵌套(> 4 层)
- [ ] 无 `print` / `console.log` / 调试代码
- [ ] 无 TODO / FIXME(必要时新建 issue 并引用)

## 三、测试

- [ ] 新代码覆盖率 >= 80%
- [ ] 单测 + 集成测全部通过
- [ ] 涉及 LLM 的改动:对应 eval dataset 不回归

## 四、安全

- [ ] 无硬编码密钥
- [ ] 用户输入有 schema 校验
- [ ] SQL 全部参数化
- [ ] PII 字段加密 / hash
- [ ] LLM 输出经 guardrail 过滤
- [ ] 多租户 `tenant_id` 在所有 API / SQL / 事件出现

## 五、可观测

- [ ] 日志结构化,含 `trace_id` / `tenant_id`
- [ ] LLM 调用接 Langfuse,带 `prompt_version`
- [ ] 关键路径加 OpenTelemetry span
- [ ] 错误抛出领域错误,而非裸 Exception

## 六、文档

- [ ] OpenAPI / proto 已更新
- [ ] 服务 README 已更新(如有结构变化)
- [ ] ADR 已写(如有架构决策)

## 七、回滚

- [ ] DB 迁移有回滚脚本
- [ ] Prompt 变更不删除旧版本
- [ ] Feature Flag 可关闭新功能(如新功能影响主流程)

## 八、PR 描述模板

```markdown
## 背景
<task 摘要>

## 改动
- ...

## 验收
\`\`\`
<执行命令与输出>
\`\`\`

## 风险
- 影响范围
- 回滚方案

## Self-check
- [x] 代码质量
- [x] 测试
- [x] 安全
- [x] 可观测
- [x] 文档
```
