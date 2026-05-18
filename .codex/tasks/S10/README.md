# S10 — 数据中台(W20-W21)

> 让客户看见"AI 帮我做了什么、做得好不好"。

## 任务列表

### S10-T01 数据采集管线
- 领域事件 → RocketMQ → Flink Job(或 Kafka Connect 等价物)→ ODS 宽表
- 三类事实表:`fct_candidate_journey`、`fct_message`、`fct_agent_run`、`fct_review`
- 维表:`dim_tenant`、`dim_job`、`dim_user`、`dim_channel`、`dim_stage`
- 入仓:阿里云 MaxCompute(可选)/ ClickHouse(默认)

### S10-T02 指标定义与 dbt 模型
- `infra/dbt/`:指标层(GMV-style):
  - 漏斗:导入 → 筛选 → 触达 → 回复 → 面试 → 入职
  - 效能:HR 平均处理时长、AI 接管率、HR 覆盖率
  - 质量:回复率 / 拒绝率 / 学历核验通过率 / 误差率
  - 成本:LLM token / 月、单候选人成本
- 指标版本化 + 文档自动生成

### S10-T03 dashboards
- `apps/hr-console/dashboards/`:
  - `/dashboards/funnel`:漏斗
  - `/dashboards/team`:团队效能
  - `/dashboards/cost`:成本
- 自助下钻 + 时间窗 + 多岗位对比

### S10-T04 报表导出
- 周报 / 月报模板 → 一键 Excel / PDF 导出
- 飞书定时推送(可订阅)

### S10-T05 数据 API
- 给客户 BI 用:`GET /v1/metrics/<name>?dim=&from=&to=`
- per-tenant API key + 频控
