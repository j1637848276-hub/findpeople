# S12 — GA 发布(W24-W25)

> 把所有 sprint 的产出收敛到一个可对外签合同的 release。

## 任务列表

### S12-T01 GA 验收清单
- 三大场景端到端通过率 >= 95%
- 安全:渗透测试报告 + 修复闭环
- 合规:个保法 / 数据安全法清单逐项打勾
- 等保二级备案准备(对客户私有化场景留通道)
- LLM 评估指标全部达标(见 PRD `06-non-functional.md`)

### S12-T02 Release 流程
- 语义化版本:`v1.0.0`
- 分支策略:`release/v1.0.0`,只接受 hotfix
- Changelog 自动生成(从 PR 标签)
- 镜像签名 + SBOM(syft / cosign)
- 升级文档(数据库迁移 / 配置 diff)

### S12-T03 灰度策略
- 内部租户 → 1 个种子客户 → 3 个灯塔客户 → 全量
- feature flag(per-tenant per-feature)
- 一键 rollback(数据库迁移可回滚 + 镜像回滚)

### S12-T04 客户上线 SOP
- onboarding 任务清单(账户 / SSO / ATS / 知识库 / 飞书 / 模型路由 / 配额 / 培训)
- 客户成功周报模板
- 健康度评分:活跃 HR 数 / Agent 接管率 / 漏斗转化 / NPS

### S12-T05 GA 后路标
- 候选人主动推荐
- 面试官辅助(面经生成 / 评估表自动整理)
- 招聘漏斗预测
- 人才池长期运营 Agent
- Workflow 编辑器(让客户自定义 journey)
