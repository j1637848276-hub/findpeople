# Codex Playbook 00 — Coding Standards

> 所有 Codex 生成的代码必须遵守。PR 自检清单见 `04-pr-checklist.md`。

## 0. 通用原则

- **领域驱动**:每个服务有清晰的限界上下文,聚合根独立,不允许跨服务直接 SQL
- **API First**:先写 OpenAPI / proto,再写实现
- **事件驱动**:跨服务通信只走 RocketMQ 领域事件
- **不可变优先**:聚合内对象返回新副本,避免共享可变状态
- **AI 是建议**:LLM 输出永远是 candidate,执行链路上必须有 guardrail + 人工/规则节点

## 1. 仓库布局规则

- monorepo,pnpm + uv + turbo
- Python 服务统一 `services/<name>/`,Node/Next.js 在 `apps/` 与 `mcp-servers/`
- 共享逻辑必须放 `packages/`,禁止跨服务直接 import 源码

## 2. Python 规范

- 版本:Python 3.12
- 包管理:`uv`
- 风格:`ruff`(format + lint),`mypy --strict`
- 框架:FastAPI(REST)、Temporal SDK(workflow)、LangGraph(agent)
- 模型层:Pydantic v2,Instructor 用于 LLM 结构化输出
- 测试:`pytest` + `pytest-asyncio`,覆盖率 >= 80%
- 目录:
  ```
  services/<svc>/
    src/<svc>/
      api/         # FastAPI router
      domain/      # 聚合根、值对象、领域事件
      application/ # use case / orchestrator
      infrastructure/ # repo / mq / external
      schemas/     # Pydantic DTO
    tests/
    Dockerfile
    pyproject.toml
  ```

## 3. TypeScript 规范

- 版本:TS 5.5+,Node 20 LTS
- 包管理:`pnpm`
- 风格:`eslint` + `prettier`(项目配置一致)
- 框架:Next.js 15(app router)、Ant Design Pro
- 状态:server state 用 TanStack Query,form 用 React Hook Form + Zod
- 测试:Vitest + Playwright,覆盖率 >= 80%

## 4. 命名

- Python:`snake_case` 文件、函数;`PascalCase` 类
- TS:`camelCase` 变量、`PascalCase` 组件/类型;hook `useXxx`
- 服务名:`<domain>-svc`(如 `candidate-svc`)
- 事件名:`<Aggregate><Verb>`(如 `CandidateImported`)
- DB 表:`snake_case` 复数(如 `candidates`)
- 常量:`UPPER_SNAKE_CASE`

## 5. 错误处理

- 显式错误,不静默吞
- 服务边界返回结构化错误响应:`{code, message, details, trace_id}`
- 领域错误用 `DomainError` 子类抛出,Application 层翻译为 HTTP 状态
- LLM 调用必须有 timeout、retry、fallback,失败回落到人工

## 6. 安全

- 不在源码硬编码任何密钥;统一从 Nacos / 环境变量读取
- PII 字段(手机/身份证/简历)必须加密存储;查询用 hash 索引
- 所有外部输入(HTTP、MQ、LLM、OCR)视为不可信,先 schema 校验
- 写 SQL 用参数化,禁止字符串拼接

## 7. 日志与可观测

- 结构化日志(JSON),固定字段:`ts, level, service, trace_id, tenant_id, msg`
- 日志直写 stdout,由 SLS 采集
- 所有跨服务调用注入 OpenTelemetry trace,网关到 LLM 全链路打通
- LLM 调用必须接 Langfuse callback,记录:prompt_version, model, cost, latency, output

## 8. 数据库

- 所有迁移用 alembic / prisma,不允许手动改 schema
- 多租户:`tenant_id` 必须出现在所有业务表,API 必须校验
- 时间字段:UTC 存储,前端转本地
- 敏感字段加列级加密(PolarDB TDE)

## 9. 测试

- 单测:聚合根、领域服务必须 100% 分支
- 集成测试:用 testcontainers 起 PG / Redis / Temporal
- 评估测试:每个 Agent 必须配套 dataset(50+ 条),回归阈值在 PR 不可降低
- E2E:Playwright 跑核心 5 流(导入 / 筛选 / 回复 / 核验 / 看板)

## 10. 提交

- Conventional Commits:`feat:` / `fix:` / `refactor:` / `docs:` / `test:` / `chore:`
- 每个 task 一个 PR,PR 标题格式:`[S<x>-T<yy>] <task title>`
- PR 描述必须填:背景、改动、验收命令、风险

## 11. 不要做

- 不写"为未来准备"的抽象 / 配置项
- 不在业务逻辑里直接调 LLM SDK,必须经 `llm-gateway`
- 不在 Agent 里直接写 SQL,必须经 service API
- 不让 LLM 自由生成数据库字段名 / 状态枚举值
- 不写"AI 自动判断的硬决策";硬决策必须由规则或人审定
