# [S2-T03] 简历解析 — OCR + 结构化抽取

## Context
S1-T03 把简历存进 OSS,本任务把简历解析为结构化字段,供 ResumeScreeningAgent 使用。

## Inputs
- S1-T03、S2-T01、S2-T02

## Deliverables
- `mcp-servers/ocr-mcp/`:MCP server,工具:
  - `extract_pdf(file_id)` → 文本(优先 PyMuPDF,扫描件回落到阿里云 OCR)
  - `extract_docx(file_id)` → 文本
  - `extract_image(file_id)` → 文本(阿里云 OCR)
- `services/agent-orchestration/src/agents/resume_parser.py`:
  - `ResumeParserAgent`(LangGraph):
    - 节点:`load_file → ocr → structure → persist`
    - `structure` 用 LLM(`resume-screening` 任务路由到 Qwen-plus),Instructor + Schema:
      ```
      ResumeFields:
        - basic: {name, gender, birth_date, phone, email, location}
        - education: list[Edu]
        - experience: list[Exp]
        - skills: list[str]
        - certificates: list[str]
        - languages: list[Lang]
        - self_intro: str
      ```
- `services/candidate-svc/application/persist_parsed.py`:消费 `ResumeParsed` 事件,把字段合并进 candidate_profile
- prompt:`packages/prompts/resume-parser/2026.05.0.md`
- 评估数据集:`tests/eval-datasets/resume-parser/v1.jsonl`(>= 30 份脱敏简历)

## Acceptance Criteria
```bash
# 上传简历后,自动触发解析
# 1 分钟内 candidate.profile 有结构化字段
# 评估脚本:
python tests/eval-datasets/resume-parser/run.py
# 字段抽取准确率 >= 85%
pytest services/agent-orchestration/tests/agents/test_resume_parser.py -q
```

## Non-Goals
- 不做简历 PII 自动脱敏(S7)
- 不做相似简历去重(S6 RAG)

## References
- US-01

## Risks / Notes
- OCR 调用必须有成本上限,单文件超过 50 页拒绝
- 抽取失败时仍保留候选人,字段空,标记 `parse_status=failed`,人工兜底
