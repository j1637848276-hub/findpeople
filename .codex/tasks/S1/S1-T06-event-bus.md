# [S1-T06] 领域事件总线 — RocketMQ Producer/Consumer

## Context
跨服务通信只走领域事件,本任务建立全公司统一的 MQ 适配层。

## Inputs
- S0-T09、S0-T11
- Playbook 00、01

## Deliverables
- `services/_shared/mq/`:
  - `producer.py`:`EventPublisher`,封装 RocketMQ 客户端
    - 方法 `publish(event: DomainEvent)`,自动:
      - topic = `<service>.<aggregate>`(如 `candidate.candidate`)
      - tag = `event_type`
      - key = `<aggregate_id>`(供顺序消息)
      - 序列化 = pydantic model_dump_json
      - header 注入 `tenant_id` / `trace_id` / `event_version`
  - `consumer.py`:`EventConsumer`
    - 装饰器 `@on_event(EventClass)` 注册处理器
    - 自动反序列化 → 类型校验 → 处理器 → ack
    - 失败重试 3 次,死信进 `<topic>.dlq`
  - `idempotency.py`:基于 Redis 的去重(key=`event:{event_id}`,TTL=7d)
- `services/_shared/mq/schemas.py`:`EventEnvelope`(包装 DomainEvent + headers)
- `infra/helm/rocketmq/`:Helm 部署(本地 docker-compose 已在 S0-T11)
- `services/audit-svc/`(本任务建立基础版):
  - 订阅所有 topic,落 `audit_logs` 表 + SLS
  - 提供 `GET /v1/audit-logs?tenant_id=&aggregate=&since=` 查询
- 集成测试:用 testcontainers 起 rocketmq,发布 + 消费一周期

## Acceptance Criteria
```bash
# 在 candidate-svc 创建一个候选人
# 在 audit-svc 中 1s 内可查到 CandidateImported 审计记录
pytest services/_shared/mq -q
```

## Non-Goals
- 不做事务消息(GA 时引入)

## References
- 架构 01

## Risks / Notes
- 顺序消息按 candidate_id 哈希到 queue
- DLQ 必须有告警(S11/S12 接入)
