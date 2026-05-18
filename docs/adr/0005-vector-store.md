# ADR 0005 — 向量库 MVP 用 pgvector,GA 引入 OpenSearch

- 状态:Accepted
- 日期:2026-05-18

## 背景

简历检索、Episodic 检索、Procedural 检索都需要向量。MVP 阶段引入太多基建会拖慢节奏。

## 决策

- **MVP**:全部用 PolarDB-PG 内置 **pgvector**(IVFFlat 起步,后续切 HNSW)
- **GA**:简历库 / 大规模向量切到阿里云 **OpenSearch 向量版**

## 备选

- 一开始就 Qdrant / Milvus:运维成本高,MVP 不必要
- OpenSearch 一开始就上:成本和复杂度都不合算

## 后果

正面:
- MVP 减少一套外部存储
- pgvector 生态成熟,迁移路径清晰

负面:
- 单库压力,QPS / 数据量 / 检索精度上限较低
- GA 要做迁移工作

## 切换阈值

任一条件触发即评估迁移:
- 单租户简历 > 50 万
- 向量检索 P95 > 200ms
- pgvector 索引重建影响业务
