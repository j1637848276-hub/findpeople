# S4 — 学历核验(W8-W9)

> MVP 三大场景之三。飞书表格触发,30s 内出结论。

## 任务列表

### S4-T01 education-check-svc 骨架
- 实体:`CheckTask`(id, candidate_id, source(feishu/manual/api), status, verdict, evidence, created_at)
- REST:`POST /v1/education-checks`、`GET /v1/education-checks/{id}`
- 状态机:pending → ocr → verifying → done / manual_required
- alembic + 单测

### S4-T02 飞书表格触发器
- `mcp-servers/feishu-mcp` 增加 `subscribe_sheet_change`(轮询 30s 或 webhook)
- sheet 行新增 → 触发 CheckTask
- 行回写:status / verdict / explanation / 详情链接

### S4-T03 EducationVerifyAgent
- LangGraph 节点:`load → ocr_diploma → match_with_resume → cross_check_school → verdict → guardrail`
- `match_with_resume`:候选人简历声明 vs 文凭实际(学校 / 专业 / 入学时间 / 毕业时间 / 学历层次 / 学位)
- `cross_check_school`:对照学校白名单(教育部认可 + 客户偏好);海外学历调中留服 API(可配置,无 key 时 manual)
- 输出 schema:`{verdict: pass/fail/manual_required, mismatch_fields, confidence, explanation, evidence_urls}`
- prompt:`packages/prompts/education-verify/2026.05.0.md`

### S4-T04 学校白名单 + 中留服适配器
- 教育部认可院校列表,内置 + 可后台维护
- `mcp-servers/zhongliuxue-mcp`:中留服查询接口(若无授权,返回 manual_required + 引导)
- 配置开关:`features.foreign_education_check.enabled`

### S4-T05 hr-console 学历核验视图
- 路由:`/education-checks`
- 列表:候选人 / 状态 / 结论 / 时间 / 操作
- 详情:OCR 原图 + 简历声明 + LLM 解释 + 证据链 + 人工覆盖入口
- 异常筛选:不合格 / 疑似伪造 / 转人工

### S4-T06 异常通知
- `manual_required` / `mismatch` 自动飞书通知(notify-mcp)
- 通知卡片含一键打开核验页面 deeplink

### S4-T07 评估集 + 回归
- `tests/eval-datasets/education-verify/v1.jsonl`(>= 50 例,含合格 / 学校不符 / 时间不符 / 学历层次不符 / 假证嫌疑)
- 与人工核验一致率 >= 90%
