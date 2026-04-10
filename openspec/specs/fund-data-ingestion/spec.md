# fund-data-ingestion Specification

## Purpose
TBD - created by archiving change build-us-fund-cli-report-agent. Update Purpose after archive.
## Requirements
### Requirement: Daily fund return ingestion
系统 MUST 采集“热门主动基金”和“热门被动基金”的指定交易日收益数据，并将结果标准化为统一字段（基金标识、基金名称、基金类型、交易日期、日收益率、数据源、抓取时间）。

#### Scenario: Successful ingestion for both fund types
- **WHEN** 用户请求某一交易日报告且数据源可用
- **THEN** 系统 SHALL 返回同时包含主动与被动基金数据的标准化结果集

#### Scenario: Partial source availability
- **WHEN** 主动基金数据源可用但被动基金数据源不可用
- **THEN** 系统 MUST 标记被动数据缺失原因，并继续返回主动基金结果与整体降级状态

### Requirement: Hot fund selection policy
系统 MUST 以可配置规则选择“热门基金”，至少支持按规模、成交活跃度或预设名单组合筛选，并记录每次筛选生成的基金池版本。

#### Scenario: Generate fund universe snapshot
- **WHEN** 系统开始采集某日数据
- **THEN** 系统 SHALL 生成当次基金池快照并持久化版本号与生成时间

#### Scenario: Empty universe guard
- **WHEN** 筛选后基金池为空
- **THEN** 系统 MUST 终止采集并返回“基金池为空”的明确错误

