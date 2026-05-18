# S11 — 商业化打磨(W22-W23)

> 离 GA 一步之遥,补齐让客户敢付钱、敢上线的最后一公里。

## 任务列表

### S11-T01 ATS 适配器(Moka / Beisen / 北森 / 自有)
- `mcp-servers/ats-mcp/`:抽象 ATS 接口
- 适配器:`MokaAdapter` / `BeisenAdapter` / `GenericRESTAdapter`
- 双向同步:候选人 / 岗位 / 阶段 / 备注 / 附件
- 增量 + 全量 + 冲突解决策略(以 ATS 为准 / 以本系统为准 / 字段级合并)
- 同步任务可视化 + 失败重放

### S11-T02 客户私有化套件
- Helm umbrella chart:一键部署全部服务
- 离线镜像包脚本:`scripts/offline/build-bundle.sh`
- 私有化检查表:无外网 / 无外部 SaaS 依赖
- 客户自己的 Qwen 私有部署接入路径(LiteLLM 配置示例)

### S11-T03 告警与 Runbook
- ARMS 告警规则:LLM 错误率、Agent 超时、MQ 堆积、DB 慢查、Temporal worker lag
- Runbook:`docs/runbook/<scenario>.md` 每类告警对应处置步骤
- 值班手册 + 应急联络

### S11-T04 性能压测
- `tests/perf/`:k6 / locust 脚本
- 关键路径 SLO:API P95 < 800ms,Agent 端到端 P95 < 8s,推送成功率 > 99%
- 压测报告 + 调优 backlog

### S11-T05 文档与培训
- 客户管理员手册 / HR 使用手册 / 招聘负责人指南
- 视频化 onboarding(脚本 + 录屏占位)
- 内部培训:工程值班 / 客户成功 SOP
