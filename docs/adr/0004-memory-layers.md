# ADR 0004 — Memory 分四层 + mem0

- 状态:Accepted
- 日期:2026-05-18

## 背景

招聘 Agent 的杀手级体验是"它记得这个候选人"。单一 RAG 不够,需要分层。

## 决策

四层 Memory:
- Working(LLM context + Redis)
- Episodic(自建于 PolarDB)
- Semantic(mem0 + PolarDB JSONB)
- Procedural(自建 + 向量索引)

## 备选

- **Zep**:graph + temporal 强,运维重,GA 后再评估
- **LangMem**:LangChain 系,绑定深
- **完全自建**:工作量大但可控

## 后果

正面:
- MVP 控制在 mem0 + PolarDB,运维简单
- Episodic / Procedural 自建,贴合招聘领域
- 后续可平滑替换为 Zep

负面:
- mem0 仍在演进
- Procedural 沉淀效果取决于真实数据量(冷启动期需谨慎)

## 实施要点

- `memory-svc` 提供统一接口
- mem0 配置 PolarDB 后端(避免引入新存储)
- Episodic 表按 (tenant, candidate, occurred_at) 索引
- 候选人删除触发四层级联清理
