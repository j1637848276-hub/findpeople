# Codex Brief — Recruit Agent

> **这是给 Codex 的总入口文件。Codex 启动时第一份必读。**
> 仓库:https://github.com/j1637848276-hub/findpeople
> 项目根:`recruit-agent/`(monorepo)

---

## 1. 任务

你要从零落地一个**企业级 AI 招聘 Agent 平台**,对标"世纪云猎",但工程上更严谨。
仓库已有完整文档(PRD / 架构 / ADR / 任务卡)。你的工作是**按任务卡逐个 PR 实现**,直到 GA。

## 2. 必读上下文(严格按顺序)

启动前你必须读完以下文件,理解整体边界。**未读完不允许动手**。

```
1. CODEX_BRIEF.md                            ← 本文件
2. README.md
3. .codex/playbooks/00-coding-standards.md
4. .codex/playbooks/01-domain-glossary.md
5. .codex/playbooks/02-api-conventions.md
6. .codex/playbooks/03-prompt-conventions.md
7. .codex/playbooks/04-pr-checklist.md
8. docs/architecture/00-overview.md
9. docs/architecture/01-domain-model.md
10. docs/architecture/02-memory.md
11. docs/architecture/03-repo-layout.md
12. docs/architecture/04-capture-layer.md   ← 数据采集层 P0
13. docs/adr/ 全部 13 篇
14. docs/prd/ 全部 7 篇
15. .codex/tasks/README.md
16. .codex/tasks/_template.md
```

## 3. 整体架构(四层切分)

```
┌────────────────────────────────────────────────┐
│ 业务工作流层  Recruit Workflow Layer           │
│  状态机 / 审核台 / 触达 / 状态推进             │
├────────────────────────────────────────────────┤
│ AI 评估层    AI Evaluation Layer (三阶段漏斗)  │
│  规则筛选 → 粗筛 (Qwen-turbo) → 精筛 (Qwen-plus)│
├────────────────────────────────────────────────┤
│ 数据处理层  Data Processing Layer              │
│  解析 / 标准化 / 去重 / Person Resolution      │
├────────────────────────────────────────────────┤
│ 数据采集层  Platform Capture Service           │
│  Adapter / 三级抽取 / 风控 / Raw Event 投递    │
└────────────────────────────────────────────────┘
                    ↑↓
            ┌────────────────┐
            │ 平台基础能力   │
            │ LLM Gateway    │
            │ Memory Service │
            │ Guardrail      │
            │ Consent Ledger │
            │ Audit / IAM    │
            │ Observability  │
            └────────────────┘
```

**硬规则**:
- 跨层只走事件总线 + 接口契约,严禁内部直接 SQL / import 跨层模块
- 采集层只采不判;AI 评估层只评分不触达;业务层只编排不直调 LLM
- 任何外发动作前必经 Consent Ledger 检查

## 4. 整体系统架构图

```mermaid
flowchart TB
    subgraph FE["前台层"]
        F1[HR 工作台]
        F2[采集任务台]
        F3[HITL Console]
        F4[管理后台]
    end

    subgraph CONV["对话编排层"]
        D1[需求理解 Agent]
    end

    subgraph TASK["采集任务中心"]
        T1[Capture Task Center]
        T2[Capture DAG<br/>Temporal]
        T3[Strategy Compiler]
    end

    subgraph CAP["数据采集层"]
        CA[Account/Profile Pool]
        CR[Risk Controller]
        CB[Adapters<br/>Zhilian/Boss/Liepin]
        CE[三级抽取引擎]
        CH[Adapter Health Monitor]
    end

    subgraph LAKE["原始数据湖"]
        L1[(Raw Events)]
        L2[(Snapshots/Evidence)]
        L3[(Risk Events)]
    end

    subgraph PROC["数据处理层"]
        P1[Ingestion]
        P2[Resume Structuring]
        P3[Person Resolution]
    end

    subgraph CC["候选人中台"]
        CC1[Candidate]
        CC2[Job]
        CC3[Identity Graph]
        CC4[Feature Store]
    end

    subgraph AI["AI 评估层 - 三阶段漏斗"]
        AI1[硬性筛选]
        AI2[粗筛 Qwen-turbo]
        AI3[精筛 Qwen-plus]
        AI4[Reranker]
    end

    subgraph WF["业务工作流层"]
        W1[Recruit Journey<br/>Temporal]
        W2[Decision Gate]
        W3[Reply Agent A/B]
        W4[Review Service]
    end

    subgraph ACT["执行层"]
        AC1[飞书/邮件/短信]
        AC2[ATS 写回]
        AC3[授权 RPA]
    end

    subgraph PLAT["平台能力"]
        PL1[LLM Gateway<br/>LiteLLM]
        PL2[Memory 4层]
        PL3[Guardrail]
        PL4[Consent Ledger]
        PL5[IAM/Audit]
        PL6[Observability]
    end

    FE --> CONV --> TASK
    F2 --> TASK
    TASK --> CAP
    CAP --> LAKE
    LAKE --> PROC
    P3 <--> CC3
    PROC --> CC1
    CC1 --> CC2 --> CC4 --> AI
    AI1 --> AI2 --> AI3 --> AI4 --> WF
    WF --> ACT
    ACT -.结果反哺.-> AI
    AI -.调用.-> PL1 & PL2 & PL3
    WF -.调用.-> PL1 & PL2 & PL3
    CAP -.合规.-> PL4
    ACT -.合规.-> PL4
    CAP & WF & ACT -.审计.-> PL5
    AI & WF -.trace.-> PL6
```

## 5. 与世纪云猎的差异化(产品定位)

| 维度 | 世纪云猎(观察) | 本系统 |
|---|---|---|
| 核心叙事 | AI HR 数字员工 | 候选人业务操作系统 + 可控 Agent |
| 业务建模 | 弱(动作流) | 强(状态机 + DDD) |
| AI 可解释 | 弱(黑盒) | 强(prompt 版本 / trace / eval) |
| 多平台 | 智联+Boss 为主 | + ATS + 飞书 + 邮件,平台中立 |
| 合规 | 客户主体责任 | Consent Ledger + 内置合规 |
| 私有化 | 弱 | Helm + 国产模型 + 数据不出域 |
| 人机协同 | 弱 | 双栏审核 + HITL Console |
| 治理 | 弱 | RBAC + 审计 + 配额 |
| 评估闭环 | 不可见 | Langfuse + Eval + A/B |

**一句话**:世纪云猎卖"AI 干活",本系统卖"AI 干活 + 老板看得清 + 法务签得了 + IT 部署得下来"。

## 6. 技术栈(已定,不议)

| 层 | 选型 |
|---|---|
| 容器 | ACK + Helm |
| 网关 | MSE Higress |
| 主库 | PolarDB-PG(含 pgvector + RLS) |
| 缓存 | Tair Redis |
| 消息 | RocketMQ |
| 长流程 | **Temporal**(招聘 Journey + Capture DAG) |
| Agent 框架 | **LangGraph** |
| LLM 网关 | **LiteLLM Proxy** |
| LLM 主力 | DashScope 通义 Plus / Max / Turbo |
| 结构化输出 | **Instructor + Pydantic v2** |
| Memory | mem0 + 自建 Episodic / Procedural |
| 浏览器 | **Playwright / Patchright** |
| 工具协议 | **MCP** |
| 可观测 | Langfuse + ARMS + SLS + OpenTelemetry |
| 内容安全 | 阿里云内容安全 + LlamaGuard |
| 前端 | Next.js 15 + AntD 5 + Pro |
| 后端 | FastAPI + uv |

## 7. 执行计划(总 14 个 Sprint)

| Sprint | 周 | 主题 |
|---|---|---|
| S0 | W0-W1 | 基建(monorepo / CI / ACK / PolarDB / LiteLLM / Langfuse / Temporal / OTel) |
| S1 | W2-W3 | 候选人中台(IAM / candidate / job / event-bus / audit / hr-console MVP) |
| **S-CAP** | **W4-W5** | **数据采集层(对标世纪云猎,P0)** |
| S2 | W4-W5 | AI 中台基座 + 三阶段评估漏斗 |
| S3 | W6-W7 | 招聘回复助手(对话 + 双栏审核 + procedural memory) |
| S4 | W8-W9 | 学历核验 |
| S5 | W10-W11 | Recruit Journey Temporal 闭环 |
| S6 | W12-W13 | Memory 四层 + RAG |
| S7 | W14-W15 | 风控与合规升级 |
| S8 | W16-W17 | 评估闭环(Eval + LLM Judge + A/B) |
| S9 | W18-W19 | 多租户 + RBAC + SSO |
| S10 | W20-W21 | 数据中台 + Dashboards |
| S11 | W22-W23 | 商业化(ATS 适配 / 私有化包 / 压测) |
| S12 | W24-W25 | GA 发布 |

S1 / S-CAP / S2 三组可并行。

## 8. 当前指令

**Codex,你现在的目标:**

> 顺序执行 S0 → S1 → S-CAP / S2(并行) → S3 → ... → S12,
> 每个 task 一个独立 PR,直到 GA。

每次开始一个 task 前:
1. 读完该 task 卡(`.codex/tasks/<sprint>/<task>.md`)
2. 读完 Acceptance Criteria
3. 检查依赖 task 是否合并
4. 在 PR 中标 `[<sprint>-T<id>] <title>`
5. 提交后用 `04-pr-checklist.md` 自检

阻塞时:
- 在 PR 描述里写 `Blocker:` + 原因 + 建议
- 不要尝试硬上,等人工 review

## 9. 红线(全局,违反即整改)

- ❌ 不允许直接连 OpenAI / DashScope SDK,必须经 LiteLLM Gateway
- ❌ 不允许绕过验证码 / 破解登录 / 伪造接口签名
- ❌ 不允许采集层做评分 / 决策 / 触达
- ❌ 不允许 LLM 直接决定"是否发送 / 拉黑 / offer"
- ❌ 不允许在源码硬编码任何密钥
- ❌ 不允许跨层直接 SQL / import
- ❌ 不允许 PII 进 Langfuse / 日志(必须脱敏)
- ❌ 不允许 git config / 跳过 hook(--no-verify)
- ❌ 不允许 push 到 main(必须 PR + review)
- ✅ 默认 ATS / 飞书 / 邮件路径,不做 Boss 自动触达(ADR-0009)

## 10. 第一个 PR

请从 `.codex/tasks/S0/S0-T01-init-monorepo.md` 开始。
PR 标题:`[S0-T01] 初始化 monorepo`

完成后回复:
```
✅ S0-T01 已完成
PR: <url>
通过的验收命令: pnpm install / uv sync / pnpm turbo run lint
下一步: S0-T02
```

---

**Good luck. 一次只做一个 task,做完再下一个。**
