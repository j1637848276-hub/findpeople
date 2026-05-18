# PRD 05 — 集成点与外部系统

## 5.1 渠道集成

| 渠道 | 用途 | 协议 | 出站 / 入站 | MVP |
|---|---|---|---|---|
| 飞书 | HR 通知、候选人对话、表格触发 | OpenAPI + 事件 webhook | 双向 | ✅ |
| 邮件 | 候选人触达、面试邀约 | SMTP / IMAP / SES API | 双向 | ✅ |
| 短信 | OTP / 关键提醒 | 阿里云短信 | 出站 | ✅ |
| 钉钉 / 企微 | 内部通知 | OpenAPI | 出站 | 占位,GA 启用 |
| Boss / 智联 | 招聘平台对话 | 平台 API / 灰产手段 | - | ❌(合规) |

每个渠道一个 MCP server,实现 `send_*` / `receive_*` / `register_webhook`。

## 5.2 ATS / HRIS 适配

- MVP 仅本系统作为单一事实源(SoR)
- S11 引入双向同步:Moka / 北森 / Beisen / 自有 ATS
- 字段映射:候选人 / 岗位 / 阶段 / 备注 / 附件
- 冲突策略:可配置(以 ATS 为准 / 以本系统为准 / 字段级合并)

## 5.3 LLM 服务

- 默认:DashScope(通义)Qwen 系列
- 备份:DeepSeek、客户私有 Qwen
- 接入方式:LiteLLM Proxy,模型路由表见 `S0-T05`
- 客户私有化时所有模型流量走客户内网

## 5.4 文件存储

- 默认:阿里云 OSS(开启 KMS 加密 + 私有 bucket)
- 私有化:MinIO 或客户自有对象存储,接口兼容 S3
- 病毒扫描:阿里云内容安全 / ClamAV(私有化兜底)

## 5.5 教育核验

- 国内学历:学校白名单 + 教育部学信网(若客户授权)
- 海外学历:中留服查询(若客户授权)
- 兜底:`manual_required`,绝不假装通过

## 5.6 内容安全

- 阿里云内容安全(主)
- 自建关键词 + LLM 自检(兜底)
- 私有化时:LLM 自检 + 关键词,可外接客户安全网关

## 5.7 身份与目录

- SSO:OIDC(钉钉 / 飞书 / 企业微信 / 通用)
- 用户同步:SCIM 2.0(GA 后)
- MFA:TOTP / 短信(可选)

## 5.8 BI / 数据出口

- API:`GET /v1/metrics/*` 给客户 BI
- 文件:周报 / 月报 PDF / Excel 自动推送
- 导出:CSV / Parquet 异步导出(权限受控)

## 5.9 Webhook(对外)

供客户系统订阅本平台事件:
- `candidate.imported / blacklisted / stage_changed`
- `review.submitted`
- `education.verdict`
- `journey.completed / paused`

签名:HMAC-SHA256;重试 3 次指数退避;失败入 DLQ + 客户后台可见。
