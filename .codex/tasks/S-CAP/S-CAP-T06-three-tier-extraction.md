# [S-CAP-T06] 三级抽取引擎(Network / DOM / Vision)

## Context
统一抽取层,三个优先级。Network > DOM > Vision。Vision 仅兜底,成本占比受限。

## Inputs
- S-CAP-T04, S-CAP-T05
- 架构 §4.8

## Deliverables
- `services/platform-capture-svc/src/.../extraction/`:
  - `network_parser.py`:
    - 用 Playwright `page.on("response")` 监听
    - 配置:`<adapter>/network_rules.yaml` 声明 URL pattern + JSONPath 抽取规则
    - 在浏览器内监听,**不裸调接口**
  - `dom_parser.py`:
    - 基于 `adapter_selector_versions` 渲染选择器
    - 结构化抽取到统一 `RawFields`
  - `vision_parser.py`:
    - 截图 → ocr-mcp(读光 OCR) + Qwen-VL 兜底
    - 仅在前两层都失败时启用
    - 配额:单 task Vision 占比 ≤ 20%(超出告警)
  - `engine.py`:
    - 三级 fallback,记录 `capture_method`
    - 字段命中率统计回 Adapter Health Monitor
- 测试:三种解析模式各 5 个用例

## Acceptance Criteria
```bash
pytest services/platform-capture-svc/tests/extraction -q
# Network 命中率 >= 80%
# Vision 占比 <= 20%
```

## Non-Goals
- 不做接口签名破解
- 不裸调平台接口

## References
- 架构 §4.8
