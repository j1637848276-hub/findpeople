# ADR 0001 — 用 Temporal 编排招聘旅程

- 状态:Accepted
- 日期:2026-05-18

## 背景

候选人从导入到入职,生命周期可能跨越数周,涉及大量超时、重试、补偿、人审节点。手写"PostgreSQL 状态机 + Celery 定时器"会让"重试一次 / 4 小时无回复跟进 / 已经在跑的流程升级版本"这些事变成事故源头。

## 决策

用 **Temporal** 作为招聘旅程的编排引擎。每个候选人的 journey 是一个 Workflow,所有外部副作用(发消息、调 LLM、写 DB)是 Activity。

## 备选

- **手写 SQL 状态机 + Celery**:成本看起来低,长期维护贵
- **AWS Step Functions**:云厂商绑定,私有化困难
- **Airflow**:面向数据,不适合长时人机交互
- **Restate**:理念正确,生态较新,企业方案缺

## 后果

正面:
- 重试 / 补偿 / 超时 / 信号是一等公民
- Workflow Versioning 解决"线上在跑流程版本升级"
- Temporal UI 即天然审计

负面:
- 需要部署 Temporal 集群(K8s 上多 4 个组件)
- 学习曲线
- workflow 代码必须满足 deterministic 约束(随机/时间/IO 必须经 Activity)

## 实施要点

- workflow 名空间:`recruit`
- task queue:`<svc>-<env>`(如 `journey-prod`)
- 重试策略默认:指数退避,最多 3 次,不可重试错误立即失败
- 关键事件 Activity 内必须发 RocketMQ 事件(给数据中台/审计)
