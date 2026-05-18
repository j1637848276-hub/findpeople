# S7 — 风控与合规(W14-W15)

> 把"能用"升级到"敢用"。每条 LLM 输出可解释、可拦截、可审计。

## 任务列表

### S7-T01 guardrail-svc 升级
- 红线规则扩展:
  - 性别 / 年龄 / 婚育 / 户籍 / 学历来源 / 残障 等歧视
  - 隐私索取(身份证、家庭住址、银行卡、薪资明细)
  - 薪资具体承诺、offer 承诺、加班 / 福利夸大
  - 引导线下、引导加私信号
  - 政治敏感、宗教、负面舆论(对竞品、对客户)
- LLM 自检升级:Qwen-plus + 多准则评分,reasons 必须罗列具体违规项

### S7-T02 Prompt Injection 防御
- 候选人输入分隔(角色分离 + system prompt 强约束)
- 关键操作必须 HR 二次确认(发送 / 拉黑 / offer)
- 检测器:对候选人消息做注入意图分类(`detect_injection_attempt`)
- 命中即拒绝并告警

### S7-T03 PII 自动脱敏中间件
- 凡是写 Episodic / Semantic / Langfuse trace 的内容,先过 PII 脱敏
- 字段:身份证、银行卡、家庭住址(到楼栋)、个人手机号(若非业务必需)
- 脱敏后保留 hash,以便业务正确比对

### S7-T04 同意管理
- 候选人 consent 字段:`messaging` / `data_collection` / `education_check` 三个布尔
- 来源记录:导入时来自 ATS / HR 手填 / 候选人自助
- 任何外发动作前强制校验,不通过即 manual_required + 通知 HR 引导取得同意

### S7-T05 数据导出与权利响应
- 候选人导出:`POST /v1/candidates/{id}:export-data`(异步 ZIP,15min 链接)
- 满足《个保法》访问 / 更正 / 删除 / 携带权利
- HR 后台权利响应工单:列表 + SLA + 审计

### S7-T06 安全测试
- 添加 OWASP LLM Top 10 自动化测试用例(注入 / 越权 / 数据泄露 / over-reliance)
- `tests/security/llm/`:每条用例标注期望行为(block / warn / pass)
- CI 中跑红队回归
