# email-delivery Specification

## Purpose
TBD - created by archiving change build-us-fund-cli-report-agent. Update Purpose after archive.
## Requirements
### Requirement: Report email delivery
系统 MUST 支持通过 SMTP 或等效邮件网关将指定日期报告发送到目标邮箱 `15005014107@163.com`，并返回可追踪的发送状态（成功、失败、重试中）。

#### Scenario: Successful email delivery
- **WHEN** 报告文本生成成功且邮件通道可用
- **THEN** 系统 SHALL 将报告发送到目标邮箱并返回成功状态

#### Scenario: Delivery failure with retry
- **WHEN** 首次发送因网络或网关临时故障失败
- **THEN** 系统 MUST 按配置重试并在最终失败时返回明确错误码与失败原因

### Requirement: Safe credential and audit handling
系统 MUST 使用受保护配置管理邮件凭证，不得在 CLI 明文输出敏感字段。系统 MUST 记录邮件发送审计信息（日期、接收人、状态、重试次数）。

#### Scenario: Credential redaction in logs
- **WHEN** 邮件发送流程记录日志
- **THEN** 日志 SHALL 屏蔽密码、令牌等敏感值

#### Scenario: Auditable delivery record
- **WHEN** 一次发送流程结束
- **THEN** 系统 MUST 写入可查询的审计记录用于后续追踪

