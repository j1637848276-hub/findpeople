# [S1-T04] candidate-svc — 去重逻辑 + 黑名单检查

## Context
HR 反复导入会重复创建候选人。需要在 import 时识别同一人,并合并历史记录;命中黑名单的候选人直接拦截。

## Inputs
- S1-T02

## Deliverables
- `services/candidate-svc/domain/dedupe.py`:
  - 三种匹配键:
    - `phone_hash` 完全匹配
    - `name + birth_date_hash` 完全匹配(姓名标准化:去空格、繁简转换)
    - `external_platform_id`(来源系统的候选人 ID)完全匹配
  - 命中规则:任一匹配即视为同一人
  - 命中后行为:返回已存在的 candidate_id,标记 `merged: true`,合并历史源(`sources` 列表追加)
- `services/candidate-svc/domain/blacklist.py`:
  - `Blacklist` 实体 + 仓储
  - 命中策略:phone_hash / email_hash / name+birth_date_hash 任一命中
- `services/candidate-svc/application/import_candidate.py`:
  - 流程:`检查黑名单 → 去重 → 创建或合并 → publish CandidateImported / CandidateMerged / CandidateBlocked 事件`
- `services/candidate-svc/api/import.py`:
  - `POST /v1/candidates:batch-import`:支持 Excel / JSON 数组
  - 异步执行(>= 100 条切到 Temporal 子流程或直接放 RocketMQ),返回 `import_job_id`
  - `GET /v1/candidates/import-jobs/{id}`:进度
- alembic:`blacklist` 表、`import_jobs` 表、`candidates.external_ids` JSONB
- 单测:对每种匹配键 + 大小写/空格变种全覆盖

## Acceptance Criteria
```bash
# 第一次导入
curl -X POST .../v1/candidates:batch-import -d '{"items":[{"name":"张三","phone":"13800000000"}]}'
# 第二次导入同一人
curl -X POST .../v1/candidates:batch-import -d '{"items":[{"name":" 张三 ","phone":"13800000000","source":"feishu"}]}'
# 返回 merged:true,sources=["manual","feishu"]
# 拉黑后再导入,返回 blocked:true
pytest services/candidate-svc/tests/unit/test_dedupe.py -q
```

## Non-Goals
- 不做模糊匹配(如手机号差一位)— 容易误判,人工兜底

## References
- US-01

## Risks / Notes
- 名字标准化避免过度激进(如易误合并的同名候选人需保留 birth_date 维度)
- 黑名单命中要写审计事件 `CandidateBlocked`
