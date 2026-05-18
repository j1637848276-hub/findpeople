# Codex 任务清单

> 每个任务一个 PR,标题格式:`[<sprint>-T<id>] <title>`
> 任务卡格式见 `_template.md`

## 路线图

| Sprint | 周 | 主题 | 任务数 |
|---|---|---|---|
| S0 | W0-W1 | 基建周 | 11 |
| S1 | W2-W3 | 候选人中台 | 8 |
| **S-CAP** | **W4-W5** | **数据采集层(对标世纪云猎)** | **10** |
| S2 | W4-W5 | AI 中台基座 + 三阶段评估漏斗 | 7 |
| S3 | W6-W7 | 招聘回复助手 | 8 |
| S4 | W8-W9 | 学历核验 | 7 |
| S5 | W10-W11 | 状态机闭环(Temporal) | 6 |
| S6 | W12-W13 | Memory + RAG | 6 |
| S7 | W14-W15 | 风控与合规 | 6 |
| S8 | W16-W17 | 评估闭环 | 5 |
| S9 | W18-W19 | 多租户 + RBAC | 5 |
| S10 | W20-W21 | 数据中台 | 5 |
| S11 | W22-W23 | 商业化打磨 | 5 |
| S12 | W24-W25 | GA 发布 | 5 |

## 依赖图(关键路径)

```
S0 (基建)
  ├→ S1 (候选人中台) ──┐
  ├→ S-CAP (采集层)  ──┤
  └→ S2 (AI 基座)    ──┼→ S3 (回复助手)
                       │  S4 (学历核验)
                       └→ S5 (状态机)
                            └→ S6 (Memory)
                                  └→ S7 (风控)
                                        └→ S8 (评估)
                                              └→ S9..S12
```

S1 / S-CAP / S2 可并行(分组开发)。S3 / S4 可并行。

## 给 Codex 的执行说明

1. **必读前置上下文**(顺序):
   - `CODEX_BRIEF.md`(根目录)
   - `.codex/playbooks/` 全部 5 个文件
   - `docs/architecture/00-overview.md` + `04-capture-layer.md`
   - `docs/adr/` 全部
2. 按 Sprint 顺序读取 task,**不要跳跃**;新增 S-CAP 与 S2 并列,可由不同人推进
3. 同 Sprint 内允许并行,但需提交独立 PR
4. 每个 task 完成后:
   - 通过 `04-pr-checklist.md` 自检
   - 提交 PR,标题与 task ID 一致
   - 如有阻塞,在 PR 描述里写 "Blocker:" + 原因 + 建议
5. 如需修改 task 卡,在 PR 中附上修改 diff,等人工 review

## 红线(全局)

- 严禁 LLM 直接连 SDK,必须经 `llm-gateway`
- 严禁绕过验证码 / 伪造请求 / 破解登录(参考 ADR-0013 §10)
- 严禁在采集层做评分、决策、触达
- 任何外发动作前必经 Consent Ledger(S-CAP-T09)
- 所有 PII 字段加密 + 列级 hash 索引,Langfuse / 日志中必须脱敏
