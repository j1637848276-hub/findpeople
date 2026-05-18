# PRD 03 — 信息架构与角色权限

## 3.1 系统对象图

```
Tenant ─┬─ User(role)
        │
        ├─ Job ─── JobRequirement(structured)
        │
        ├─ Candidate ─┬─ CandidateProfile (Semantic Memory)
        │             ├─ Resume(s) → File(OSS)
        │             ├─ Conversation(s) → Message(s)
        │             ├─ Screening(s)
        │             ├─ EducationCheck(s)
        │             └─ JourneyState
        │
        ├─ ReviewTask
        ├─ AgentRun
        ├─ AuditLog
        ├─ KnowledgeDoc(RAG)
        └─ Strategy(Procedural Memory)
```

## 3.2 角色与权限矩阵(MVP)

| 资源 / 动作 | tenant_admin | hr_lead | recruiter | interviewer | auditor | readonly |
|---|---|---|---|---|---|---|
| Tenant 配置 | RW | - | - | - | R | R |
| User / Role 管理 | RW | R | - | - | R | - |
| Job CRUD | RW | RW | RW | R | R | R |
| Candidate CRUD | RW | RW | RW | R | R | R |
| Candidate 删除 | RW | - | - | - | - | - |
| 黑名单 | RW | RW | R | - | R | - |
| 上传 / 下载简历 | RW | RW | RW | R | R | - |
| 触发评分 / 重新评分 | RW | RW | RW | - | - | - |
| 审核回复草稿 | RW | RW | RW | - | R | - |
| 学历核验 | RW | RW | RW | - | R | R |
| 知识库 | RW | RW | R | R | R | R |
| 数据导出 | RW | RW | - | - | RW | - |
| 审计查询 | R | R | - | - | RW | - |
| Dashboard | R | R | R | R | R | R |

约定:RW = 读写,R = 只读,`-` = 无权限。
跨租户访问一律拒绝;只有 `system` 内部账户能跨租户(用于平台运维)。

## 3.3 数据可见性

- 默认:同租户内 HR 可见全部岗位与候选人。
- 可选(配置):岗位维度可见性约束(只看自己负责岗位的候选人)→ 进 GA backlog。
- 候选人粘性:某候选人首位接触 HR 默认成为"主联系人",其它 HR 只读 + 提交"申请协作"。
