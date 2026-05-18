# [S1-T02] candidate-svc — 聚合根 + Repository + OpenAPI

## Context
候选人是核心域聚合根。本任务建立 candidate-svc 的领域模型、仓储、对外 REST API。

## Inputs
- S0-T04、S0-T09、S0-T10、S1-T01
- 架构 `01-domain-model.md`

## Deliverables
- `services/candidate-svc/`(用模板生成):
  - `domain/candidate.py`:
    - `Candidate` 聚合根(dataclass / Pydantic)
    - 值对象:`PhoneHash`、`Stage`、`Consent`、`ImportSource`
    - 领域行为:`import_from()`、`blacklist()`、`update_profile()`、`mark_stage()`
    - 内部维护 `events: list[DomainEvent]`,在仓储 `save()` 后由 application 层 publish 到 RocketMQ
  - `domain/profile.py`:`CandidateProfile` 子实体(JSONB 存)
  - `domain/resume.py`:`Resume`(简历元数据,文件实际在 OSS)
  - `domain/errors.py`:`CandidateNotFound`、`Blacklisted`、`DuplicateCandidate`
  - `infrastructure/repo.py`:SQLAlchemy 仓储,PII 字段加密(借助 PolarDB pgcrypto)
  - `application/use_cases.py`:`CreateCandidate`、`GetCandidate`、`UpdateStage`、`Blacklist`
  - `api/candidates.py`:REST:
    - `POST /v1/candidates`(单个创建)
    - `GET /v1/candidates/{id}`
    - `GET /v1/candidates`(分页 + 过滤 stage/source)
    - `POST /v1/candidates/{id}:blacklist`
    - `PATCH /v1/candidates/{id}/profile`
  - `schemas/candidate.py`:Pydantic DTO
  - alembic 迁移:`candidates` / `candidate_profiles` / `resumes` 表(含 tenant_id、加密列)
  - openapi.yaml 生成 + CI 校验
  - 单测 + 集成测试

## Acceptance Criteria
```bash
pytest services/candidate-svc -q   # 全绿,覆盖率 >= 80%
# 启动后:
curl -X POST localhost:8002/v1/candidates -H "Authorization: Bearer $T" \
  -H "X-Tenant-Id: t1" \
  -d '{"name":"张三","phone":"13800000000","source":"manual"}'
# 200,返回 id
curl localhost:8002/v1/candidates/{id}
```

## Non-Goals
- 不做批量导入(S1-T03)
- 不做去重逻辑(S1-T04)

## References
- 架构 01

## Risks / Notes
- 加密字段不可作为 ORDER BY;查询用 hash 列
- 所有 REST 调用必须经过 IAM 中间件
