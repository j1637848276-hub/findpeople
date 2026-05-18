# Memory 架构

> Agent 与 Workflow 的本质区别是 Memory。本系统采用四层 Memory + RAG。

## 四层 Memory

| 层级 | 用途 | 生命周期 | 存储 |
|---|---|---|---|
| Working | 当前对话上下文 | 单次 Agent run | LLM context window + Redis |
| Episodic | 与候选人的历史事件 | 与候选人同期 | PolarDB-PG `episodes` 表 + 时间索引 |
| Semantic | 候选人结构化画像 | 与候选人同期 | mem0(facts)+ PolarDB JSONB |
| Procedural | 话术 / 策略效果 | 全局长期 | PolarDB + 向量索引 |

## RAG 知识库(独立于 Memory)

```
公司介绍 / 福利 / 文化
岗位 JD / 要求 / 薪资范围
标准话术 / 异议应对
不能说的话(禁用清单)
```

存于 pgvector,按 tenant 隔离。

## Memory Service 接口

```python
class MemoryService:
    async def get_working(self, run_id: str) -> WorkingMemory: ...
    async def append_episode(self, candidate_id: str, event: Episode) -> None: ...
    async def query_episodes(self, candidate_id: str, *, since: datetime | None,
                             limit: int = 20) -> list[Episode]: ...
    async def update_semantic(self, candidate_id: str, facts: dict) -> None: ...
    async def get_semantic(self, candidate_id: str) -> CandidateProfile: ...
    async def record_procedural(self, strategy_id: str, outcome: Outcome) -> None: ...
    async def query_procedural(self, context: dict, k: int = 5) -> list[Strategy]: ...
```

## Episodic 表(PolarDB)

```sql
CREATE TABLE episodes (
  id UUID PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  candidate_id UUID NOT NULL,
  occurred_at TIMESTAMPTZ NOT NULL,
  event_type TEXT NOT NULL,
  channel TEXT,
  summary TEXT NOT NULL,
  payload JSONB NOT NULL,
  embedding vector(1024),
  CONSTRAINT episodes_tenant_cand_idx UNIQUE (tenant_id, candidate_id, id)
);
CREATE INDEX ON episodes (tenant_id, candidate_id, occurred_at DESC);
CREATE INDEX ON episodes USING ivfflat (embedding vector_cosine_ops);
```

## Semantic 抽取流程

每次 Agent run 后:
1. 收集本轮新增对话 + Agent 输出
2. 触发 `SemanticExtractAgent`(轻量)抽取候选人字段:
   - 期望薪资 / 期望地点 / 稳定性顾虑 / 家庭情况 / 跳槽原因 / 关注点
3. 与现有 Profile diff,写入 mem0 + PolarDB
4. 发出 `CandidateProfileUpdated` 事件

## Procedural 沉淀

```sql
CREATE TABLE strategies (
  id UUID PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  scope JSONB,             -- 适用上下文(岗位类型、候选人画像特征)
  prompt_version TEXT,     -- 关联 prompt
  template TEXT,           -- 话术模板
  metrics JSONB,           -- {sent, replied, accepted, declined}
  embedding vector(1024)
);
```

每次回复发送后,根据候选人后续反应(回复/拒绝/已读未回)更新 metrics。

ReplyDraftAgent 调用时:
1. 提取上下文向量(岗位类型 + 候选人画像)
2. 召回 top-K 高 reply_rate 的 strategy
3. 作为 few-shot 注入

## 检索融合

ReplyDraftAgent 的上下文构造顺序:
```
1. RAG: 知识库召回(岗位+公司+话术)            top-5
2. Episodic: 候选人最近 20 条事件              ≤ 20
3. Semantic: 候选人 Profile JSON               压缩
4. Procedural: 类似情境下高效话术              top-3
5. Working: 本次对话历史                       最近 10 轮
```

## 隐私

- Episodic / Semantic 写入前过 PII 抽取与脱敏(身份证、家庭住址、银行卡)
- 候选人触发"删除"后,异步 24h 内清理所有 Memory + 索引
- mem0 内部存的也是脱敏后的 facts,不存原文
