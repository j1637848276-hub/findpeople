# [S-CAP-T05] ZhilianAdapter PoC(搜索 + 列表 + 详情)

## Context
首个 Adapter,验证整体管线。仅在客户授权账号 + 受控 Profile 中执行。

## Inputs
- S-CAP-T02, S-CAP-T03, S-CAP-T04
- 架构 §4.7

## Deliverables
- `services/platform-capture-svc/src/.../adapters/zhilian/`:
  - `adapter.py`:实现 `PlatformAdapter` 协议
  - `selectors_v1.json`:对照架构文档列出的页面元素
    ```
    /app/recommend → .recommend-item / .recommend-resume-item / .resume-item__basic / .resume-item__experience
    /app/search → .search-resume-item-wrap / .search-resume-item / .resume-item__basic / .resume-item__experience
    /app/potential → .potential-item / .potential-resume-item
    /app/candidate → .resume-list__inner / .resume-item__inner / .resume-item__extra
    ```
    全部进 `adapter_selector_versions` 表,version=`zhilian.<page>.<key>@v1`
  - 三个核心动作:
    - `open_search(query)`:导航 + 关键词输入 + 应用筛选
    - `collect_list(limit)`:读取列表卡片
    - `collect_detail(card)`:打开详情 + 抽取
  - `risk_signals.py`:智联特定的验证码 / 弹窗特征
- 集成测试(用录制的 HAR + DOM fixtures):
  - `tests/integration/zhilian/test_search.py`
  - `tests/integration/zhilian/test_list.py`
  - `tests/integration/zhilian/test_detail.py`
- 不联网测试用 Playwright `page.route` mock 接口

## Acceptance Criteria
```bash
pytest services/platform-capture-svc/tests/integration/zhilian -q
# 全部通过(纯 mock,不真打网络)
# manual smoke(可选,在客户授权账号下):
python scripts/capture/zhilian_smoke.py --account <id> --keyword 助教 --limit 5
# 控制台输出 5 条候选人摘要,raw_capture_events 落库
```

## Non-Goals
- 不做"打招呼/聊天"动作(违反 ADR-0009)
- 不做申请岗位 / 投递操作
- 不做 Vision 兜底(T06)

## References
- 架构 §4.7
- ADR-0009 / 0013

## Risks / Notes
- 智联 ToS 必须人工核对一次,合规结论写入 ADR-0013 附录
- selector 版本号必须从 v1 起步,后续 UI 改版升 v2 / v3
