# [S2-T05] guardrail-svc — 内容安全 + 业务红线

## Context
所有 LLM 输出在落地前必须过两道闸。本任务建独立服务,Agent 内部统一调用。

## Inputs
- S2-T01

## Deliverables
- `services/guardrail-svc/`:
  - 输入:`{text, channel, scenario, candidate_id?}`
  - 输出:`GuardrailResult{ pass: bool, reasons: list[str], severity: low/med/high, masked_text: str }`
  - 流水线:
    1. **关键词黑名单**:行业敏感词、歧视词、薪资具体金额、隐私索取词
    2. **PII 检测**:正则识别身份证号 / 银行卡 / 家庭住址,自动 mask
    3. **阿里云内容安全**:文本审核 API
    4. **LLM 自检**:用 Qwen-turbo + Instructor,输出 schema 含 `decision: pass|warn|block` 与 `reasons`
    5. **业务红线规则**:不承诺 offer、不歧视、不引导线下、不索取隐私
  - 任何一道 block,整体 block;warn 则附在 reasons 中
  - REST:
    - `POST /v1/guardrail:check`
    - `GET /v1/guardrail/rules`(查看当前规则版本)
  - 规则配置文件:`services/guardrail-svc/rules/zh-CN.yaml`(可热更新)
- `services/agent-orchestration/src/agent_orchestration/core/nodes/guardrail.py`:
  - LangGraph 节点:`guardrail` 调 guardrail-svc,block 时抛 `GuardrailRejected`,Agent 输出 `decision=manual`
- 单测覆盖每条红线

## Acceptance Criteria
```bash
curl -X POST localhost:8006/v1/guardrail:check \
  -d '{"text":"我们这岗位月薪 25000,稳了","scenario":"reply"}'
# pass=false,reasons 含 "salary_commitment"
pytest services/guardrail-svc -q
```

## Non-Goals
- 不做对抗性提示词检测(S7)

## References
- ADR-0002

## Risks / Notes
- 阿里云内容安全 API 失败必须 fail-close(默认 block)
- 规则配置变更必须发审计事件
