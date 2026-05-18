# [S2-T04] ResumeScreeningAgent — 简历筛选评分

## Context
MVP 三大场景之一。给候选人 + 岗位评分,输出推荐 / 拒绝 / 转人工。

## Inputs
- S1-T05(job-svc 结构化 JD)
- S2-T03(简历结构化字段)
- S2-T01、S2-T02

## Deliverables
- `services/agent-orchestration/src/agents/resume_screening.py`:
  - `ResumeScreeningAgent`(LangGraph):
    - 节点图:`load_jd_and_resume → hard_check → soft_score → explain → guardrail → persist`
    - `hard_check`:规则引擎,匹配学历 / 年限 / 必备证书,任一不达标 → `reject`(配 `mandatory_fail` 原因)
    - `soft_score`:LLM 调 Qwen-plus,0-100 评分 + 多维度子分(技能 / 经验 / 行业 / 稳定性 / 教育)
    - `explain`:汇总 matches / risks / decision(recommend / reject / manual)
    - 输出 schema:
      ```python
      class ResumeScoreResult(BaseModel):
          score: int  # 0-100
          dims: ScoreDims
          matches: list[str]
          risks: list[str]
          decision: Literal["recommend", "reject", "manual"]
          reason: str
          prompt_version: str
      ```
- `services/candidate-svc/application/persist_screening.py`:消费 `ResumeScreened` 事件,写入 `candidate_screenings` 表(可多次评分,保留历史)
- prompt:`packages/prompts/resume-screening/2026.05.0.md`(参考 Playbook 03 模板,含 Guardrail 部分)
- 评估数据集:`tests/eval-datasets/resume-screening/v1.jsonl`(>= 50 对 JD+简历,标注 HR 决策)
- API:候选人详情页拉评分:`GET /v1/candidates/{id}/screenings?job_id=`

## Acceptance Criteria
```bash
curl -X POST localhost:8005/v1/agents/resume-screening:run \
  -d '{"candidate_id":"...","job_id":"..."}'
# 5s 内返回完整 ResumeScoreResult
python tests/eval-datasets/resume-screening/run.py
# 与 HR 决策一致率 >= 75%
pytest services/agent-orchestration/tests/agents/test_resume_screening.py -q
```

## Non-Goals
- 不做候选人主动推荐(GA)
- 不做评分 A/B(S8)

## References
- US-02、ADR-0002

## Risks / Notes
- 必须在 prompt 中明确禁止性别/年龄/学历来源歧视
- 评分必须可追溯到 prompt_version + model + raw_output
