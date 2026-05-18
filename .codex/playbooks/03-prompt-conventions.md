# Codex Playbook 03 — Prompt Conventions

## 原则

- **Prompt 即代码**,版本化在 `packages/prompts/` 或 Langfuse Prompt 管理
- **结构化输出强制**:Agent 调用必须用 Instructor + Pydantic Schema
- **角色分离**:System / Developer / User / Tool 严格区分
- **示例驱动**:复杂任务用 few-shot,样本来自真实历史(脱敏)
- **拒答优先**:不确定的事让 LLM 输出 `"decision": "manual"`,不要硬猜

## 模板结构

每个 prompt 文件:

```
packages/prompts/<agent>/<version>.md
```

格式:
```markdown
---
agent: ResumeScreeningAgent
version: 2026.05.0
model_task: resume_screening
schema: ResumeScoreResult
---

# System
你是一名资深招聘专家...

# Developer
评分维度:
1. 硬性要求是否满足
2. ...

# Few-shot
[输入示例]
[输出示例]

# User Template
{{ jd }}
---
{{ resume_text }}
```

## 命名

- 版本号:`YYYY.MM.<seq>`,如 `2026.05.0`
- 变更必须新建版本,旧版本保留至少 90 天用于回归

## 禁止事项

- 不得在 prompt 中硬编码模型名、API key、表名
- 不得让 LLM 输出 SQL、可执行命令、文件路径
- 不得在 prompt 中包含 PII;模板用占位符
- 不得让 LLM 决策"是否发送"——只能输出 draft + reason

## Guardrail Prompt 必含

```
请遵守以下硬规则:
- 不承诺薪资具体金额、不承诺 offer
- 不歧视性别/年龄/婚育/地域/民族/学历来源
- 不索取候选人个人隐私(身份证号、家庭住址)
- 不引导候选人参与与招聘无关活动
- 如不确定,输出 decision=manual
```

## 评估

每个 prompt 对应:
- `tests/eval-datasets/<agent>/v<version>.jsonl`(>= 50 条)
- 指标:意图分类 F1 / 简历评分 MAE / 人工通过率
- CI 在 PR 阶段对增量 prompt 做回归
