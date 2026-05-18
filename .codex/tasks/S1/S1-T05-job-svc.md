# [S1-T05] job-svc — 岗位 CRUD + JD 结构化抽取

## Context
岗位是简历筛选与回复生成的关键上下文。MVP 至少要把岗位的硬性要求结构化,供 ResumeScreeningAgent 使用。

## Inputs
- S0-T05、S0-T10、S1-T01

## Deliverables
- `services/job-svc/`(模板生成):
  - `domain/job.py`:`Job` 聚合根
    - 字段:`title`、`department`、`location`、`salary_min/max`、`work_type`(full / part / intern)、`raw_jd_text`、`structured_requirements`(JSONB)、`status`(draft / published / closed)
  - `domain/jd_extractor.py`:从 raw_jd_text 抽取结构化要求
    - 必备:学历、工作年限、技能列表、必须证书、外语等级
    - 加分:领导经验、项目规模、特定行业
    - 实现:调 LLM(`reply-draft` 或专用 `jd-extract` 模型),Instructor + Pydantic schema
  - REST:
    - CRUD `/v1/jobs`
    - `POST /v1/jobs/{id}:extract-jd`:重新抽取
    - `POST /v1/jobs/{id}:publish` / `:close`
  - alembic:`jobs` 表
  - 事件:`JobPublished`、`JobClosed`、`JobJDExtracted`
  - prompt 文件:`packages/prompts/jd-extractor/2026.05.0.md`
  - 单测 + 集成测试,带 5 个真实 JD 样本(脱敏)

## Acceptance Criteria
```bash
curl -X POST .../v1/jobs -d '{"title":"高级 Java 工程师","raw_jd_text":"..."}'
# 返回 id
curl -X POST .../v1/jobs/{id}:extract-jd
# structured_requirements 字段非空,含 education / years / skills 等
pytest services/job-svc -q
```

## Non-Goals
- 不做岗位推荐(GA)
- 不做 JD 模板库(后续)

## References
- ADR-0010

## Risks / Notes
- LLM 抽取必须有兜底:抽取失败时仍可保存岗位,只是 `structured_requirements` 为空
- prompt 必须输出 `decision=manual` 字段,标识"无法可靠抽取"
