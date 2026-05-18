# [S1-T03] candidate-svc — 简历上传 + OSS 直传 + 病毒扫描

## Context
HR 通过浏览器上传简历(PDF/Word/Excel),系统直传 OSS,异步解析。需要安全(病毒扫描)+ 合规(签名 URL)。

## Inputs
- S1-T02
- ADR PolarDB / OSS

## Deliverables
- `services/file-svc/`(独立服务,只负责文件):
  - `POST /v1/files:presign-upload` → 返回 OSS 直传 URL(15min 有效),带 callback
  - OSS 回调 `POST /webhooks/oss/callback`:校验签名,写入 `files` 表
  - 触发病毒扫描(阿里云内容安全 API,异步 job),完成后发 `FileScanned` 事件
  - 提供 `GET /v1/files/{id}:presign-download`(15min)
- `services/candidate-svc/api/resumes.py`:
  - `POST /v1/candidates/{id}/resumes:upload-init`:从 file-svc 拿 presign URL
  - `POST /v1/candidates/{id}/resumes`:绑定已上传 file_id,触发 `ResumeUploaded` 事件
- `services/candidate-svc/application/parse_resume.py`:
  - 消费 `FileScanned` 事件,确认无毒后启动解析(本任务先 stub,真正解析在 S2)
- `apps/hr-console/`:占位上传组件(后续 S1-T08 完成 UI)

## Acceptance Criteria
```bash
# 1. 申请 presign
curl -X POST localhost:8003/v1/files:presign-upload \
  -H "Authorization: Bearer $T" -H "X-Tenant-Id: t1" \
  -d '{"filename":"resume.pdf","content_type":"application/pdf"}'
# 拿到 url

# 2. PUT 文件到 OSS(本地用 minio)
curl -X PUT "$URL" --data-binary @resume.pdf

# 3. 绑定到候选人
curl -X POST localhost:8002/v1/candidates/{id}/resumes \
  -d '{"file_id":"..."}'

# 4. 病毒扫描完成后,RocketMQ 出现 FileScanned 事件
```

## Non-Goals
- 简历内容解析放 S2
- 不做断点续传(GA)

## References
- 架构 01

## Risks / Notes
- presign URL 必须限定 content_type + size,禁止任意上传
- 大文件 > 20MB 拒绝
- OSS bucket 私有,禁止公网读
