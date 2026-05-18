# [S-CAP-T07] Raw Event Builder + 证据存储

## Context
采集层的输出端。schema 严格 + 证据完整 + 投递可靠。下游处理层只看事件,不关心平台。

## Inputs
- S-CAP-T01..T06
- 架构 §4.10, §6

## Deliverables
- `services/platform-capture-svc/src/.../events/builder.py`:
  - 统一构造 `RawCaptureEvent`(schema 见架构 §6)
  - 字段缺失时 → `partial=true`,不丢弃
  - `content_hash` 计算 → 幂等
  - PII 字段过 `services/_shared/security/pii_masker`(身份证 / 银行卡 / 家庭住址 → mask + hash)
- `events/evidence.py`:
  - 截图 / DOM 快照 / Network response body 三类证据上传 OSS
  - 路径:`oss://recruit-agent/capture/<tenant>/<task>/<event>/<kind>.<ext>`
  - 链接签名 15min 有效
- `events/publisher.py`:
  - 投递 RocketMQ topic `capture.raw`,tag = platform,key = `platform_candidate_key`
  - 双写:PolarDB `raw_capture_events` + RocketMQ
  - 失败重试 3 次 + DLQ
- alembic:`raw_capture_events`、`capture_evidence_files`(架构 §5)
- 集成测试:从模拟 list/detail → 完整事件落库 + MQ 消息可消费

## Acceptance Criteria
```bash
pytest services/platform-capture-svc/tests/events -q
# 在 hr-bff 订阅 capture.raw,可收到完整事件
psql -c "SELECT count(*) FROM raw_capture_events" # >= 测试条数
# OSS 证据可下载
```

## Non-Goals
- 不做处理层解析(由 P1-P6 在数据处理层做)

## References
- 架构 §4.10 §5 §6
