# S8 — 评估闭环(W16-W17)

> 没有评估就没有迭代。让每一次 prompt / 模型变更都有数据说话。

## 任务列表

### S8-T01 eval-svc — 离线回归引擎
- 数据集管理:`tests/eval-datasets/<agent>/<version>.jsonl`(版本化)
- runner:对指定 agent + dataset 跑批,产出 `EvalRun`(metrics、samples、耗时、成本)
- Metrics 抽象:exact_match / regex / llm_judge / custom python
- REST:`POST /v1/eval-runs`、`GET /v1/eval-runs/{id}`
- CI 触发:prompt 文件变更或 PR 标签 `eval:required` → 跑回归

### S8-T02 LLM-as-Judge
- judge prompt 集合:`packages/prompts/judges/`
  - reply-quality(语气 / 准确 / 合规 / 个性化)
  - screening-explanation(理由是否站得住脚)
  - education-verdict(结论是否对应证据)
- judge 用 Qwen-max,确保不与被评模型相同
- 输出 1-5 分 + 理由

### S8-T03 在线 A/B 实验
- LiteLLM router_settings 按 tenant + bucket(用户 hash)路由
- prompt 双版本注册到 Langfuse,version A/B
- 指标采集:回复率 / HR 通过率 / 审核耗时 / 候选人满意(后续问卷)
- 实验配置:`POST /v1/experiments`(scope、bucket、metrics、stop rule)
- 自动停止条件:统计显著或最大样本达到上限

### S8-T04 数据集自动扩充
- 从生产采样(去敏)→ 人工标注台 → 入数据集
- 标注 UI:`/admin/datasets`(管理后台,简化版)
- 命名:`<agent>_<scenario>_<yyyymm>.jsonl`

### S8-T05 评估看板
- `/dashboards/eval`
- 维度:Agent / Prompt 版本 / 模型
- 趋势图:每次 release 的关键指标变化
- 红线告警:回归指标低于 baseline 3% 自动通知
