# [S-CAP-T04] Adapter 抽象 + Adapter Health Monitor

## Context
每个平台一个 Adapter,接口契约统一。配套 Health Monitor 监控字段命中率,UI 改版自动熔断。

## Inputs
- S-CAP-T01, S-CAP-T02, S-CAP-T03
- 架构 §4.7, §4.9

## Deliverables
- `services/platform-capture-svc/src/.../adapters/base.py`:
  ```python
  class PlatformAdapter(Protocol):
      platform: str
      version: str
      async def open_search(ctx, query) -> PageContext: ...
      async def apply_filters(ctx, filters) -> PageContext: ...
      async def collect_list(ctx, limit) -> list[ListCard]: ...
      async def open_detail(ctx, card) -> PageContext: ...
      async def collect_detail(ctx) -> CandidateDetail: ...
      async def detect_risk(ctx) -> RiskSignal | None: ...
  ```
- `adapters/_selectors/registry.py`:
  - 选择器版本化:`<platform>.<page>.<key>@v<n>`
  - 表 `adapter_selector_versions`(架构 §5)
  - 同一 key 多版本并存,通过 `active=true` 切换
  - 改选择器即升版本,旧版保留至少 30 天
- `health/monitor.py`:
  - 每次 collect 记录:字段命中率 / 字段缺失率 / 抽取耗时 / Vision 占比
  - Sliding window 10min 命中率 < 90% → 熔断 Adapter(置 status=degraded)
  - 自动恢复:命中率回升至 95% 持续 30min → resume
  - 熔断时通知 admin-portal + 飞书(notify-mcp)
- `api/`:
  - `GET /v1/adapters/health`:Adapter 健康总览
  - `POST /v1/adapters/{platform}:resume`(管理员手动恢复)
- alembic:`adapter_selector_versions`、`adapter_health_metrics`

## Acceptance Criteria
```bash
pytest services/platform-capture-svc/tests/adapters -q
# 注入 mock adapter,模拟 5 次 collect 命中率 50% → 熔断
# resume API 可恢复
```

## Non-Goals
- 不实现具体 Adapter(T05 智联)

## References
- 架构 §4.7 §4.9
