# ADR 0006 — 工具层全部 MCP 化

- 状态:Accepted
- 日期:2026-05-18

## 背景

外部触达(飞书/邮件/ATS/OCR/招聘平台)需要给多个 Agent 复用,且需统一权限、审计、配额。

## 决策

所有外部工具暴露为 **MCP Server**(stdio + HTTP transport),由 agent-orchestration 通过 MCP Client 调用。

## 备选

- 直接 Python 函数 + 装饰器:最快,但复用 / 权限分散
- 自定义 RPC:重新发明轮子

## 后果

正面:
- 工具与模型解耦
- 权限和审计在 MCP Server 统一
- 客户带来的 ATS 出 MCP Server,即插即用
- 跨 Agent 复用零成本

负面:
- 增加抽象层
- 需要为每个工具写 MCP wrapper

## 实施要点

- MCP Server 列在 `mcp-servers/`,每个独立部署
- 命名:`<service>-mcp`(如 `feishu-mcp`)
- 必须接 IAM(校验调用方租户与权限)
- 必须发 `ToolInvoked` 审计事件
- 配额:per-tenant + per-tool,在 MCP Server 内部限流
