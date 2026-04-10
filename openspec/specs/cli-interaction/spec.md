# cli-interaction Specification

## Purpose
TBD - created by archiving change build-us-fund-cli-report-agent. Update Purpose after archive.
## Requirements
### Requirement: Interactive CLI session
系统 MUST 提供交互式 CLI 会话，支持用户输入自然语言或命令式文本来请求指定日期报告。CLI MUST 在会话中回显解析后的目标日期、任务状态与最终结果。

#### Scenario: Parse valid report request
- **WHEN** 用户输入“帮我生成 2026-04-08 的报告并发送邮件”
- **THEN** CLI SHALL 识别目标日期为 `2026-04-08` 并进入任务执行流程

#### Scenario: Reject invalid date format
- **WHEN** 用户输入的日期不是 `YYYY-MM-DD` 格式
- **THEN** CLI MUST 返回格式错误提示并引导用户重新输入

### Requirement: Execution progress feedback
CLI MUST 在长耗时任务中输出阶段性进度（至少包含采集、缓存、报告、邮件四阶段），并在失败时输出可操作的下一步建议。

#### Scenario: Show staged progress
- **WHEN** 请求进入执行态且总耗时超过 3 秒
- **THEN** CLI SHALL 逐阶段显示当前执行节点与状态

#### Scenario: Display actionable error hint
- **WHEN** 邮件发送失败
- **THEN** CLI MUST 显示失败原因摘要与可重试命令提示

