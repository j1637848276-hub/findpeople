# PRD 02 — 关键场景与流程

> 配 `00-overview.md` 第 4 节,提供更细粒度的流程图与异常分支。

## 2.1 简历批量筛选

```
HR 端                后端                       Agent
 │ 上传 zip/excel ──→ │
 │                    │ ── presign URL ──→ OSS
 │ ←── 上传完成 ─────  │
 │                    │ 触发 ParseJob (Temporal)
 │                    │   ├ OCR / 结构化抽取 (ResumeParserAgent)
 │                    │   ├ 去重 / 黑名单
 │                    │   └ 创建 Candidate
 │                    │ 触发 ScreeningJob
 │                    │   └ ResumeScreeningAgent → score / decision
 │ ←── 列表实时推送 ── │
 │ 一键覆盖决策 ────→ │ 写 audit + procedural memory
```

**异常**:
- OCR 失败 → 重试 2 次 → 标 `parse_status=failed`,候选人保留,UI 红字提示
- LLM 评分失败 → `decision=manual`,推到审核台
- 同一份简历重复上传 → 命中去重,UI 提示"已存在,合并 sources"

**关键 SLA**:100 份简历总耗时 ≤ 5min,P95 单份 ≤ 8s。

## 2.2 招聘回复助手

```
候选人 ──飞书/邮件──→ webhook → conversation-svc
                                   │
                                   ▼
                       IntentClassifyAgent
                                   │
                                   ▼
                       ReplyDraftAgent (RAG + Memory)
                                   │
                                   ▼
                       Guardrail + 创建 ReviewTask
                                   │
                  HR 双栏审核 (选 A/B / 编辑 / 拒绝)
                                   │
                                   ▼
                       notify-mcp 发送  →  候选人
                                   │
                                   ▼
                       MessageSent 事件 → procedural feedback
```

**异常**:
- 意图低置信度 (`< 0.6`) → 默认 `other`,审核台提示 HR 选择类目
- Guardrail block → ReviewTask 标红,HR 必须明确放行或 reject
- 候选人 24h 未读 → 跟进策略入队(S5)

## 2.3 学历核验

```
HR 飞书表格新增行 → feishu-mcp 监听 → CheckTask
                                          │
                                          ▼
                        EducationVerifyAgent
                          ├ OCR(图片/PDF)
                          ├ 与简历声明 diff
                          ├ 学校白名单 / 中留服 API
                          └ verdict (pass/fail/manual)
                                          │
                                          ▼
                        写回飞书表格 + 通知 HR
```

**异常**:
- 文凭模糊不可识别 → `manual_required`,通知 HR 上传清晰版
- 与简历声明不一致 → `mismatch`,HR 红牌
- 海外学历且未配置中留服 → `manual_required`

## 2.4 招聘 Journey 状态机(S5 落地)

```
imported → screening → screen_passed → greeting_pending → greeted → replied
   ↓             ↓             ↓              ↓                       ↓
 black     reject_resume   reject_screen  candidate_silent           interested
                                                                       ↓
                                            interview_scheduled → interviewed → offered → onboarded
                                                                                              ↓
                                                                                          rejected
```

任意阶段可 → `manual_required` / `blacklisted`。
