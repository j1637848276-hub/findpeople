# S6 — Memory + RAG 完整化(W12-W13)

> 让 Agent 真正"记得这个候选人",并具备公司知识库支撑。

## 任务列表

### S6-T01 Episodic Memory 实现
- `episodes` 表加向量列(1024 维 Qwen embedding)
- 每次 Agent run、消息、阶段变更自动 append
- 查询:`recent(n)` + `similar(query, k)` 双通道
- 替换 S2-T06 的占位实现

### S6-T02 Semantic Memory + mem0 接入
- 部署 mem0 + PolarDB 后端
- SemanticExtractAgent:每轮交互后异步抽取候选人 facts
- Profile 字段:期望薪资、地点偏好、跳槽原因、稳定性顾虑、家庭情况、关注点
- 与现有 candidate_profile 合并,冲突时新值优先 + 保留历史

### S6-T03 Procedural Memory 检索
- strategies 表加 embedding
- 写入路径:reviewed-and-sent + outcome 反馈链路
- 检索:按 (job_type, candidate_profile_features) 向量召回 top-K
- 在 ReplyDraftAgent / GreetingDraftAgent 注入 few-shot

### S6-T04 rag-svc — 知识库
- 知识类目:公司介绍 / 福利 / 文化 / 岗位 JD / 标准话术 / 禁用清单
- 入库:Markdown / PDF / Excel,分块 + 向量化(Qwen embedding)
- REST:`POST /v1/rag:query`、CRUD `/v1/rag/docs`
- 多租户隔离 + 版本号

### S6-T05 检索融合策略
- `services/agent-orchestration` 加统一上下文构造器
- 顺序:RAG top-5 → Episodic 最近 20 + 相似 5 → Semantic profile → Procedural top-3 → Working
- token 预算 + 截断策略(优先级低的先截)

### S6-T06 候选人数据删除链路
- `POST /v1/candidates/{id}:erase`(tenant_admin 权限)
- 异步 Temporal workflow:级联清理 candidate / conversations / episodes / semantic / files / vectors / Langfuse trace
- 24h SLA + 完成事件 + 审计
