# PRD 04 — UX 关键页面与交互约定

## 4.1 导航结构(hr-console)

```
顶栏: Logo · 租户切换 · 通知 · 当前用户
侧栏:
  · 收件箱(Inbox)         ← 默认首页
  · 候选人(Candidates)
      └ 列表 / 详情 / 导入 / 黑名单
  · 岗位(Jobs)
      └ 列表 / 详情(JD/筛选/管线)
  · 学历核验(Education Checks)
  · 知识库(Knowledge)
  · 仪表盘(Dashboards)
      └ 漏斗 / 团队 / 成本
  · 设置(Settings)
      └ 用户与角色 / 渠道 / 模型路由 / Webhook
```

## 4.2 关键页面规约

### 4.2.1 Inbox(双栏审核台)
- 左:`ReviewTask` 列表,字段:候选人 / 类型 / 优先级 / SLA 倒计时 / 关联岗位
- 右:任务详情,分区:
  - 候选人卡片(画像 / 评分 / 阶段 / 历史)
  - 对话历史(右下,可折叠)
  - 草稿 A / B 双栏 Diff,顶部高亮 Guardrail 提示
  - 操作区:发送 A / 发送 B / 编辑 / 拒绝(必选原因)
- 快捷键:`J/K` 切任务、`A/B` 选择、`E` 进编辑、`Cmd+Enter` 发送

### 4.2.2 候选人详情
- Tab:概览 / 简历 / 对话 / 评分 / 学历核验 / Journey 时间线 / 审计
- "概览"显示 Semantic Memory 字段,可直接编辑(写回 memory-svc)
- 时间线条目展示 prompt_version + model + 触发人,可点开看 Langfuse trace

### 4.2.3 岗位详情
- 概览 / JD 结构化字段(可重新抽取) / 候选人管线(漏斗) / 评分排行榜 / 设置

### 4.2.4 Dashboards
- 漏斗:Sankey / 瀑布,支持下钻到候选人列表
- 团队:HR 工作量、采纳率、平均响应时长
- 成本:LLM token、单候选人成本、模型分布

## 4.3 视觉与无障碍

- AntD 5 design token,主色"招聘蓝"(可由租户覆盖)
- 表格全部支持虚拟滚动 + 列固定 + 列宽记忆
- 关键操作必须有撤销提示(toast 5s)
- 颜色不作为唯一信息载体(色盲友好)
- 键盘可达性:tab order、focus ring、aria-label
- WCAG 2.2 AA(GA 前完成审计)

## 4.4 移动端

- MVP 不做原生 App
- 飞书小程序占位:审核任务通知 + 候选人详情只读 + 一键审核(GA)
