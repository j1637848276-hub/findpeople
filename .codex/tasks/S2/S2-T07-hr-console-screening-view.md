# [S2-T07] hr-console 简历筛选页 + 评分展示

## Context
让 HR 在 UI 看到 ResumeScreeningAgent 的输出,做覆盖与反馈。是 S2 的可演示出口。

## Inputs
- S1-T08、S2-T04

## Deliverables
- `apps/hr-console/`:
  - 路由:
    - `/jobs/[jobId]/screening`:候选人评分列表
      - 表格列:候选人 / 分数 / 决策 / 匹配点(top3)/ 风险点(top3)/ HR 决策 / 操作
      - 排序:分数降序;过滤:决策、stage
      - 行展开:完整 ResumeScoreResult + LLM 输出原文
      - 操作:覆盖决策(recommend/reject/manual)+ 备注 → `POST /v1/candidates/{id}/screenings/{sid}:override`
    - `/candidates/[id]`:详情页加"评分历史"区块,显示每次评分的 prompt_version + model + 时间 + override 历史
  - 组件:
    - `ScoreBadge`:分数 + 颜色(>=80 绿、60-80 黄、<60 红)
    - `DecisionTag`:recommend / reject / manual / override
    - `EvidenceList`:matches / risks 用图标+文字
- `services/candidate-svc/api/screenings.py`:
  - `POST /v1/candidates/{id}/screenings/{sid}:override`:HR 覆盖,记录 audit + 用作 procedural memory 反馈样本
- E2E:`tests/e2e/screening.spec.ts`(导入 → 触发评分 → 查看 → 覆盖)

## Acceptance Criteria
```bash
pnpm dev --filter hr-console
# /jobs/<id>/screening 看到 5 个候选人评分,可点开看 LLM 输出
# 覆盖决策后审计有记录
pnpm exec playwright test screening.spec.ts
```

## Non-Goals
- 不做批量操作(S3 接审核台一并)
- 不做对比视图(GA)

## References
- US-02

## Risks / Notes
- LLM 输出原文显示时,长文本要折叠,避免列表卡顿
- 覆盖原因建议为枚举 + 自由文本,后续可作为 prompt 改进信号
