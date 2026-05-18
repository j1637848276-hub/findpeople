# ADR 0013 — 数据采集层独立成中台

- 状态:Accepted
- 日期:2026-05-18

## 背景

为对标"世纪云猎"等 AI HR 产品,本系统需具备从招聘平台(智联 / Boss / 猎聘 / 前程无忧)等抓取候选人数据的能力。早期会有冲动把"采集 + 解析 + 评分 + 触达"放到同一个 Agent / 模块,理由是"快"。这条路在第二个平台接入时必崩,在合规审计时必输。

## 决策

把数据采集独立为 **Platform Capture Service** 中台,与数据处理层、AI 评估层、业务工作流层硬切分。该层只输出 `RawCaptureEvent`,严禁直接写候选人主表 / 调 LLM 做评分 / 触达。

## 备选

- 单 Agent 大脑(同世纪云猎):快速 demo,长期不可维护
- 仅做 ATS 集成,不做平台采集:商业上失去差异化
- 完全外包给 RPA 工具(影刀/UiPath):数据可观测、可审计能力不足

## 后果

正面:
- 平台扩展性:新增平台 = 新增一个 Adapter,不动其他层
- 模型独立演进:换 LLM 不影响采集
- 数据可重放:UI 改版可凭 Raw 重跑,不需重采(省客户账号风控配额)
- 合规可控:Consent Ledger 在采集前置检查,法务可签
- 故障隔离:Adapter Health Monitor 熔断单平台,不波及全局

负面:
- 工程复杂度增加(多一层服务,多一组 schema)
- 跨层调试需要事件 + trace_id 关联
- 初期开发成本略高(估增 2 周)

## 实施要点

- 服务命名:`platform-capture-svc` + `capture-task-svc`
- 不允许任何业务服务直接 import 采集层代码
- 跨层只走 `RawCaptureEvent`(RocketMQ topic `capture.raw`)
- 选择器版本化(`<platform>.<page>.<key>@v<n>`),改版必须升版本
- 严禁动作清单见 `docs/architecture/04-capture-layer.md` 第 10 节
- 任务卡:`.codex/tasks/S-CAP/`
