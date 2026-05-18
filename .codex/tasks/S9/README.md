# S9 — 多租户 + RBAC 强化(W18-W19)

> 从"单租户跑通"升级到"客户自助、互不串数据"。

## 任务列表

### S9-T01 租户隔离强化
- 全部表强制 `tenant_id NOT NULL` + 行级 policy(PolarDB RLS)
- ORM 层注入 `tenant_id` 上下文,缺失即拒绝(SafeSession)
- 跨租户查询走专用系统账户 + 审计

### S9-T02 自助开通流程
- `admin-portal`:超管创建租户 + 初始管理员 + 默认配额
- 一键发邀请邮件 / 飞书 ,首次登录改密 + 完成租户配置向导

### S9-T03 角色与权限矩阵
- 角色:tenant_admin / hr_lead / recruiter / interviewer / auditor / readonly
- 权限矩阵文档化(`docs/rbac/matrix.md`)
- UI:权限不足组件级隐藏 + 后端二次校验
- 权限变更审计

### S9-T04 SSO 与组织同步
- OIDC(钉钉 / 飞书 / 企业微信 / 通用 OIDC)
- SCIM 2.0(GA 后)
- 用户组 → 角色映射规则

### S9-T05 配额与计费占位
- 维度:LLM token / Agent run / Storage / 候选人数
- per-tenant per-day 软限 + 月度硬限
- 接口:`/v1/quota`、超额返回 429 + 告警
- 计费记录(只记账,不出账,GA 接入)
