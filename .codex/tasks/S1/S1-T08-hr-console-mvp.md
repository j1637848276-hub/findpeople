# [S1-T08] hr-console MVP — 候选人列表 + 详情 + 导入

## Context
S1 阶段需要可点的最小 UI,让 HR 看到候选人列表、详情、上传简历、批量导入。

## Inputs
- S1-T01、S1-T02、S1-T03、S1-T04、S0-T09

## Deliverables
- `apps/hr-console/`(Next.js 15 app router):
  - 基础:`pnpm create next-app` 后定制
  - 主题:Ant Design 5 + Pro Components
  - 状态:TanStack Query + Zustand(局部)
  - 客户端:用 `packages/sdk` 自动生成
  - 鉴权:登录页 + token 管理(存于 httpOnly cookie via Next.js route handler)
  - 路由:
    - `/login`
    - `/candidates`:列表(虚拟滚动,支持过滤 stage/source/搜索)
    - `/candidates/[id]`:详情(基本信息、简历列表、时间线占位、Stage 操作)
    - `/candidates/import`:批量导入(Excel + 飞书表格 URL + 单条)
    - `/jobs`:岗位列表(占位)
    - `/blacklist`:黑名单管理
  - 组件:`packages/ui` 中放可复用(StageTag、ConfidenceBadge、CandidateCard)
  - i18n:zh-CN(MVP)+ 英文桩
- E2E:`tests/e2e/candidates.spec.ts`(Playwright)覆盖登录 → 导入 → 看列表 → 详情

## Acceptance Criteria
```bash
pnpm dev --filter hr-console
# http://localhost:3001 可登录、看候选人、导入 5 条 Excel
pnpm exec playwright test candidates.spec.ts
```

## Non-Goals
- 不做审核台(S3)
- 不做漏斗看板(S5/S10)

## References
- US-01、US-06

## Risks / Notes
- 大列表必用虚拟滚动(rc-virtual-list / TanStack Virtual)
- 上传走 S1-T03 的 presign 流程,UI 显示真实进度
