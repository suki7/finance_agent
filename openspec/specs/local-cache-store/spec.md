# local-cache-store Specification

## Purpose
TBD - created by archiving change build-us-fund-cli-report-agent. Update Purpose after archive.
## Requirements
### Requirement: Date-keyed cache persistence
系统 MUST 将标准化基金数据按 `trade_date + fund_id` 写入本地缓存目录，并支持从缓存快速读取。缓存目录结构 MUST 可配置，默认按 `cache/funds/YYYY-MM-DD/*.json` 组织。

#### Scenario: Write cache after ingestion
- **WHEN** 指定日期采集成功完成
- **THEN** 系统 SHALL 为该日期生成缓存文件并记录写入元数据

#### Scenario: Read cache for repeat request
- **WHEN** 用户再次请求同一日期报告且缓存有效
- **THEN** 系统 MUST 直接读取缓存而不是重复调用外部数据源

### Requirement: Idempotent update and invalidation
系统 MUST 对同一日期请求保持幂等：同源同版本输入下重复执行不会产生冲突数据。系统 MUST 支持按日期清理或强制刷新缓存。

#### Scenario: Idempotent rerun
- **WHEN** 同一日期在无强制刷新参数下被重复执行
- **THEN** 缓存键值与报告输入 SHALL 保持一致且不会产生重复记录

#### Scenario: Forced refresh
- **WHEN** 用户明确指定强制刷新
- **THEN** 系统 MUST 重新采集并覆盖该日期缓存，同时记录刷新原因

