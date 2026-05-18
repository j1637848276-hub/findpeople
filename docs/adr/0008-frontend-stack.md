# ADR 0008 — 前端技术栈选择

- 状态:Accepted
- 日期:2026-05-18

## 背景

需要构建 HR 控制台、面试官端、租户管理后台多个 Web 应用,并保证团队产出一致、组件可复用。

## 决策

- **框架**:Next.js 15(App Router)+ React 19
- **语言**:TypeScript 5.x,strict 模式
- **UI 库**:Ant Design 5 + Pro Components(中后台体验贴近国内 HR 习惯)
- **状态**:TanStack Query(服务端数据)+ Zustand(局部 UI 状态)
- **表单**:React Hook Form + Zod
- **请求**:`packages/sdk` 自动生成的 axios client
- **样式**:Tailwind CSS + AntD token 桥接
- **i18n**:next-intl,zh-CN 主,en 桩
- **测试**:Vitest(单元)+ Playwright(E2E)
- **打包**:Turbopack(dev)+ Next.js build(prod)

## 备选

- Vue + Element Plus:团队 React 经验更多
- 自研组件库:周期太长,不现实
- 纯 SPA(Vite + React Router):后续 SSR / RSC 能力扩展受限

## 后果

正面:
- App Router + RSC 让审核台、对话视图首屏更快
- AntD Pro 中后台模板省下大量布局工作
- TS strict + Zod 减少运行时错误

负面:
- AntD bundle 偏大,需要按需加载 + Tree shaking 检查
- App Router 与部分老生态(如 antd v4)有兼容坑,锁定 v5 起步

## 实施要点

- 公共组件放 `packages/ui`,严禁业务侧重写
- 所有 API 调用经 SDK,禁止直接 fetch
- 严禁使用 `any`,`unknown` 必须收窄
