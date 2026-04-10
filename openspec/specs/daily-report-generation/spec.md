# daily-report-generation Specification

## Purpose
TBD - created by archiving change build-us-fund-cli-report-agent. Update Purpose after archive.
## Requirements
### Requirement: Daily text report composition
系统 MUST 根据指定日期的基金数据生成中文文字报告，至少包含：日期、主动/被动基金分组摘要、Top 涨跌项、数据完整性说明、免责声明。报告 MUST 可直接用于邮件正文发送。

#### Scenario: Generate complete report
- **WHEN** 指定日期数据完整且可用
- **THEN** 系统 SHALL 生成包含全部必选段落的报告文本

#### Scenario: Generate degraded report
- **WHEN** 数据存在缺失或部分采集失败
- **THEN** 系统 MUST 在报告中显式标注缺失范围与可靠性说明

### Requirement: Deterministic report output
在输入数据集不变的前提下，系统 MUST 生成稳定一致的报告结构与段落顺序，避免重复请求产生语义冲突版本。

#### Scenario: Stable output under same input
- **WHEN** 同一日期使用相同缓存数据重复生成报告
- **THEN** 报告章节结构与核心统计值 SHALL 保持一致

