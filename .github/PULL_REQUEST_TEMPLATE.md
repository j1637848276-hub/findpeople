## 背景

关联 task: `[Sx-Tyy]`

## 改动

-

## 验收

```text

```

## 风险

- 影响范围:
- 回滚方案:
- Blocker:

## Self-check

### 需求与设计

- [ ] PR 关联 task ID
- [ ] 实现了 task 文件中所有 Deliverables
- [ ] Acceptance Criteria 全部通过
- [ ] 与领域术语表一致
- [ ] 与 API 规范一致

### 代码质量

- [ ] 通过 `ruff check` / `ruff format --check`
- [ ] 通过 `mypy --strict` / `tsc --noEmit`
- [ ] 函数 < 50 行,文件 < 800 行
- [ ] 无深嵌套(> 4 层)
- [ ] 无调试代码
- [ ] 无 TODO / FIXME

### 测试

- [ ] 单测 + 集成测全部通过
- [ ] 新代码覆盖率 >= 80% 或本 task 不涉及运行时代码
- [ ] 涉及 LLM 的改动:对应 eval dataset 不回归

### 安全

- [ ] 无硬编码密钥
- [ ] 用户输入有 schema 校验或本 task 不涉及用户输入
- [ ] SQL 全部参数化或本 task 不涉及 SQL
- [ ] PII 字段加密 / hash 或本 task 不涉及 PII
- [ ] LLM 输出经 guardrail 过滤或本 task 不涉及 LLM
- [ ] 多租户 `tenant_id` 在所有 API / SQL / 事件出现或本 task 不涉及业务数据

### 可观测

- [ ] 日志结构化,含 `trace_id` / `tenant_id` 或本 task 不涉及日志
- [ ] LLM 调用接 Langfuse,带 `prompt_version` 或本 task 不涉及 LLM
- [ ] 关键路径加 OpenTelemetry span 或本 task 不涉及运行时
- [ ] 错误抛出领域错误,而非裸 Exception 或本 task 不涉及运行时

### 文档

- [ ] OpenAPI / proto 已更新或本 task 不涉及 API
- [ ] 服务 README 已更新或本 task 不涉及服务
- [ ] ADR 已写或本 task 不涉及架构决策

### 回滚

- [ ] DB 迁移有回滚脚本或本 task 不涉及 DB
- [ ] Prompt 变更不删除旧版本或本 task 不涉及 Prompt
- [ ] Feature Flag 可关闭新功能或本 task 不影响主流程
