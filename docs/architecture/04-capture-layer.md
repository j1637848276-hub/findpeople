# 数据采集层架构(Platform Capture Service)

> 对标"世纪云猎"的核心差异化能力。本文档是数据采集层的工程设计依据。
> 所有采集相关任务卡(`S-CAP-T*`)实施前必读。

## 0. 设计原则(硬规则,不可违反)

1. **只采不判**:采集层不评分、不决策、不触达。
2. **客户授权账号**:仅在客户授权下的账号 / Profile 中执行,不绕过登录、不破解、不假冒。
3. **节奏与风控**:行为应像"勤奋 HR",不应像"机器人"。绕过验证码、改 UA 伪造请求等动作禁止。
4. **证据可重放**:每次采集留存 Raw Response / DOM 快照 / 截图,UI 改版可凭原始数据重跑。
5. **合规前置**:任何外发采集动作前必经 Consent Ledger 检查;不命中合法依据即拒绝执行。
6. **跨层只走事件**:采集层产出 `RawCaptureEvent` 进 RocketMQ,严禁直接调下游服务表。
7. **失败显式**:采集失败 / 风控触发 / 验证码弹出必须显式 Signal 主流程,不静默重试到错。

## 1. 定位

> 在客户授权账号和受控浏览器内,从招聘平台稳定、可审计、可恢复地采集原始候选人数据。

它不是 RPA 工具,是面向数据可观测、可重放、可合规的采集中台。

## 2. 边界

| 类别 | 该层做 | 严禁 |
|---|---|---|
| 输入 | Capture Task | 业务规则、JD 评分需求 |
| 处理 | 登录态、导航、抓取、节奏、风险检测 | 评分、决策、状态推进 |
| 输出 | Raw Capture Event + 证据文件 | Candidate 写入(由处理层负责) |
| 触达 | 不触达 | 任何外发消息 |

## 3. 整体架构

```mermaid
flowchart TB
    A[Capture Task] --> B[Strategy Compiler]
    B --> C[Capture DAG Workflow<br/>Temporal]

    C --> D[Session Manager]
    D --> E1[Account Pool]
    D --> E2[Browser Profile Pool]
    D --> E3[Proxy Pool 可选]

    D --> F[Browser Runtime<br/>Playwright/Patchright]

    F --> G[Risk Controller]
    G -.节奏/限速/熔断.-> F
    G -.告警.-> R1[Risk Event Bus]

    F --> H{Adapter Router}
    H --> H1[ZhilianAdapter]
    H --> H2[BossAdapter]
    H --> H3[LiepinAdapter]
    H --> H4[QianchengAdapter]

    H1 & H2 & H3 & H4 --> I[Page Action<br/>Nav/Search/List/Detail/State]

    I --> J[Adapter Health Monitor<br/>命中率/字段缺失率]
    J -.熔断.-> H
    J -.通知.-> ADM[Admin Console]

    I --> K[Three-tier Extraction]
    K --> K1[Network Parser]
    K --> K2[DOM Parser]
    K --> K3[Vision Parser]

    K --> L[Raw Event Builder<br/>schema 校验+证据打包]

    L --> M1[(OSS<br/>截图/HTML)]
    L --> M2[(PolarDB<br/>raw_capture_events)]
    L --> N[Capture Event Bus<br/>RocketMQ]

    F -.异常.-> O[HITL Console]
    O --> O1[验证码人工识别]
    O --> O2[登录过期扫码]
    O --> O3[风控异常确认]
    O -.恢复信号.-> C

    PL[Consent Ledger] -.检查.-> B
    PL -.记录.-> L
```

## 4. 关键模块

### 4.1 Capture Task Center
- 入口:HR 自助 / 需求理解 Agent / 系统调度
- Task schema:
```json
{
  "task_id": "cap_001",
  "tenant_id": "t_001",
  "platform": "zhilian",
  "source": "search|recommend|potential|candidate",
  "job_context": { "platform_job_number": "...", "internal_job_id": "..." },
  "query": { "keywords": [...], "filters": {...} },
  "limits": { "max_list_items": 100, "max_detail_items": 30 },
  "strategy_profile": "gentle|standard|cautious",
  "consent_basis": "tenant_account|opt_in|public|ats",
  "created_by": "user_xxx"
}
```

### 4.2 Strategy Compiler
- 把任务转换为执行参数:节奏档、账号选择、profile 选择、并发上限、单步超时
- 三档策略:
  - `gentle`:新账号 / 新 profile / 新平台,慢速 + 少量 + 不打开详情过多
  - `standard`:健康账号 + 健康 profile,常规速率
  - `cautious`:近期触发风控的账号或 profile,降速到 60% 并强制人工确认

### 4.3 Capture DAG Orchestrator
- 用 Temporal Workflow 表达多步骤采集
- 支持 Signal:`pause` / `resume` / `cancel` / `human_resolved`
- 失败语义:可重试、不可重试、需人审三类显式区分

### 4.4 Session Manager
- 一企业一账号一独立 Browser Profile,加密存储
- 不存明文密码,扫码登录优先
- 登录态过期 → 推 HITL,不自动凑

### 4.5 Account Pool & Browser Profile Pool
- 账号:健康度 = f(连续可用天数, 验证码触发率, 登录稳定性, 平台风控告警次数)
- Profile:同上 + 浏览器指纹一致性
- 低分进入冷却池(7-30 天),高分优先调度
- 严禁同账号并发,严禁不同账号共用 profile

### 4.6 Risk Controller
- 节奏:动作间隔 8-25s 随机 + 详情页打开数上限 + 每批后休息 2-5min + 日上限
- 检测:验证码 / 登录失效 / 权益弹窗 / 异常回 302 / 账号冻结 → Risk Event
- 出错策略:**避免 + 停止**,不绕过

### 4.7 Adapter
- 每平台一个,负责理解平台页面
- 接口契约统一:`open_search`、`apply_filters`、`collect_list`、`open_detail`、`collect_detail`、`detect_risk`
- 选择器版本化:`zhilian.search.list_card@v3`,改版即升版
- 不调 LLM、不做评分

### 4.8 Three-tier Extraction
- 优先级:Network Parser → DOM Parser → Vision Parser
- Network Parser 在浏览器内监听响应,不裸调接口
- Vision Parser 仅在 DOM/Network 都无法稳定取数时启用,成本控制:单任务 ≤ 20%

### 4.9 Adapter Health Monitor
- 指标:字段命中率、字段缺失率、平均抽取耗时、Vision 占比
- 命中率 < 90% 自动熔断该 Adapter,推送告警 + 引导工程升级选择器版本
- 历史趋势进 ARMS Dashboard

### 4.10 Raw Event Builder
- 严格 schema 校验,缺字段 → 标记 partial 而非报错丢弃
- 打包证据:Network response body / DOM 快照 / 截图,统一 OSS 路径
- 投递:RocketMQ topic `capture.raw`,tag 平台名,key=`platform_candidate_key`

### 4.11 HITL Console
- 验证码 / 登录过期 / 风控异常 / 二次确认统一入口
- 用 Temporal Signal 挂起 / 恢复 workflow
- 必须有 SLA 与超时(默认 30min 未处理 → 任务失败)

## 5. 数据模型

```sql
-- 采集账号
CREATE TABLE capture_accounts (
  id UUID PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  platform TEXT NOT NULL,
  display_name TEXT,
  status TEXT,                 -- active/cooling/disabled
  health_score INT,
  last_login_at TIMESTAMPTZ,
  notes TEXT
);

-- 浏览器 profile
CREATE TABLE capture_browser_profiles (
  id UUID PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  account_id UUID REFERENCES capture_accounts(id),
  fingerprint_hash TEXT,
  storage_uri TEXT,            -- 加密 profile 存储位置
  status TEXT,
  health_score INT
);

-- 采集会话
CREATE TABLE capture_sessions (
  id UUID PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  account_id UUID,
  profile_id UUID,
  started_at TIMESTAMPTZ,
  ended_at TIMESTAMPTZ,
  status TEXT
);

-- 采集任务
CREATE TABLE capture_tasks (
  id UUID PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  platform TEXT,
  source TEXT,
  query_json JSONB,
  limits_json JSONB,
  strategy_profile TEXT,
  consent_basis TEXT,
  status TEXT,                 -- created/running/paused/risk_blocked/completed/failed/cancelled
  workflow_id TEXT,            -- Temporal workflow id
  started_at TIMESTAMPTZ,
  finished_at TIMESTAMPTZ,
  created_by UUID
);

-- 任务步骤(可选,Temporal history 已足够时可省)
CREATE TABLE capture_task_steps (
  id UUID PRIMARY KEY,
  task_id UUID REFERENCES capture_tasks(id),
  step_name TEXT,
  status TEXT,
  started_at TIMESTAMPTZ,
  ended_at TIMESTAMPTZ,
  error TEXT
);

-- 原始采集事件
CREATE TABLE raw_capture_events (
  id UUID PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  task_id UUID,
  platform TEXT,
  event_type TEXT,
  source_page TEXT,
  platform_candidate_key TEXT, -- 平台候选人 ID(用于跨平台 Identity Resolution)
  job_context_json JSONB,
  capture_method TEXT,         -- network/dom/vision
  raw_json JSONB,
  raw_text TEXT,
  screenshot_uri TEXT,
  html_snapshot_uri TEXT,
  content_hash TEXT,           -- 用于幂等
  captured_at TIMESTAMPTZ,
  UNIQUE(tenant_id, task_id, content_hash)
);

-- 风控事件
CREATE TABLE risk_events (
  id UUID PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  task_id UUID,
  account_id UUID,
  profile_id UUID,
  platform TEXT,
  risk_type TEXT,              -- captcha/login_expired/abnormal_modal/rate_limited
  severity TEXT,
  message TEXT,
  screenshot_uri TEXT,
  created_at TIMESTAMPTZ
);

-- 证据文件
CREATE TABLE capture_evidence_files (
  id UUID PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  event_id UUID,
  kind TEXT,                   -- screenshot/html/network_body
  uri TEXT,
  bytes BIGINT,
  created_at TIMESTAMPTZ
);

-- Adapter 选择器版本
CREATE TABLE adapter_selector_versions (
  platform TEXT,
  page TEXT,
  selector_key TEXT,
  version TEXT,
  selector_json JSONB,
  hit_rate NUMERIC,
  active BOOLEAN,
  PRIMARY KEY(platform, page, selector_key, version)
);
```

所有表必须有 `tenant_id` + RLS。

## 6. 事件契约

```json
// capture.raw / event_type=CandidateDetailCaptured
{
  "event_id": "evt_xxx",
  "tenant_id": "t_001",
  "task_id": "cap_001",
  "platform": "zhilian",
  "event_type": "CandidateDetailCaptured",
  "source_page": "search",
  "platform_candidate_key": "JM10000123456",
  "job_context": { "platform_job_number": "...", "internal_job_id": "..." },
  "capture_method": "network",
  "raw_json": { "...": "..." },
  "raw_text": "...",
  "screenshot_uri": "oss://recruit-agent/capture/...",
  "html_snapshot_uri": "oss://recruit-agent/capture/...",
  "consent": {
    "basis": "tenant_account",
    "purpose": "recruit_screening",
    "retention_until": "2029-05-18T00:00:00Z"
  },
  "risk_snapshot": {
    "action_interval_ms": 14320,
    "captcha_detected": false,
    "login_status": "ok"
  },
  "captured_at": "2026-05-18T10:30:00+08:00",
  "schema_version": "1.0"
}
```

下游处理层只消费此事件,不关心平台差异。

## 7. 与其他层的接口

| 上游/下游 | 接口 | 形式 |
|---|---|---|
| 需求理解 Agent → Capture Task | `POST /v1/capture-tasks` | REST |
| Capture DAG → 处理层 | `RawCaptureEvent` | RocketMQ |
| Adapter 升级告警 → 管理后台 | `AdapterHealthDegraded` | Webhook + UI |
| 风控告警 → 运营 | Risk Event | RocketMQ + 飞书机器人 |
| 验证码 / 登录过期 → HITL | Temporal Signal | gRPC + UI |
| 合规检查 ↔ Consent Ledger | `POST /v1/consent:check` | REST |

## 8. 观测与告警

最低指标:
- 任务成功率(总 / 平台 / 账号 / Profile)
- 单步耗时分布
- 验证码触发频次
- 登录失败率
- Adapter 字段命中率(每个 page 每个 selector_key)
- Vision 兜底使用率
- 风控事件分布
- HITL 等待时长

告警:
- 单账号当日验证码 > 3 次 → 自动冷却
- Adapter 命中率 < 90% (10min 滚动) → 熔断 + 通知
- HITL 队列积压 > 30min → 告警

## 9. 安全与合规

- 账号凭据 / Profile 加密存储,密钥来自 KMS,per-tenant
- 不存明文密码;Cookie / token 仅存储在 Profile 内
- Raw Event 中 PII 字段进 PolarDB 前过 PII Scanner(身份证 / 银行卡 / 家庭住址默认掩码,保留 hash)
- 删除请求(候选人 / 租户)级联清理:Raw Events / Snapshots / Evidence / Risk Events
- 严禁的动作:破解验证码、伪造请求签名、绕过登录、批量注册账号、爬非授权账号能见数据

## 10. 不做(明确边界)

- 不做未授权的接口直调
- 不做指纹欺骗以伪造账号身份
- 不做反爬绕过(WAF / 风控接口)
- 不做账号批量自动注册
- 不做任何形式的"模拟用户登录"
- 不接管"自动打招呼/聊天"——这是工作流层 + 执行层的事,且默认走人工二次确认

## 11. 与世纪云猎的差异

| 维度 | 世纪云猎(观察) | 本系统 |
|---|---|---|
| 采集与决策 | 混在一个 Agent | 严格四层切分 |
| 数据可重放 | 弱 | Raw + Snapshot + Evidence,UI 改版可重跑 |
| 合规链路 | 客户主体责任 | 内置 Consent Ledger + 删除链路 |
| Adapter 健康 | 改版即坏 | Health Monitor + 熔断 + 选择器版本化 |
| 触达 | 自动化为主 | 默认 HR 二次确认,审计完整 |
| 私有化 | 弱 | Helm + 国产模型 + 数据不出域 |
