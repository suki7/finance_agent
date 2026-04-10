# multi-agent-orchestration Specification

## Purpose
TBD - created by archiving change build-us-fund-cli-report-agent. Update Purpose after archive.
## Requirements
### Requirement: Agent orchestration workflow
系统 MUST 采用可配置的多智能体编排流程，并将一次“按日期生成基金报告”请求拆分为意图解析、数据采集、缓存查询、报告生成、邮件发送五类子任务。编排层 MUST 记录每个子任务的开始时间、结束时间、执行结果与错误信息，以支持可观测与重放。

#### Scenario: Successful end-to-end orchestration
- **WHEN** 用户在 CLI 发起某日期报告请求且所有子任务执行成功
- **THEN** 编排层 SHALL 按既定顺序完成子任务并返回成功状态，且全链路执行日志可查询

#### Scenario: Sub-task failure propagation
- **WHEN** 任一子任务返回失败（例如数据采集超时）
- **THEN** 编排层 MUST 中止后续依赖任务，返回结构化错误并给出失败任务标识

### Requirement: Integration boundary with format_agent-core
系统 MUST 明确定义与 `/Users/mac/Downloads/HUAWEI/project/format_agent-core` 的边界：底层公共能力（如通用 Agent 运行时、工具注册、消息协议）由 core 提供，业务特定能力（基金领域逻辑、报告模板、邮箱目标）由本项目实现。边界契约 MUST 通过接口文档或类型定义固定。

#### Scenario: Core capability reuse
- **WHEN** 编排层初始化运行环境
- **THEN** 系统 SHALL 从 core 加载基础运行能力并在本项目注入业务 Agent 扩展

#### Scenario: Contract mismatch handling
- **WHEN** core 接口版本不兼容或关键能力缺失
- **THEN** 系统 MUST 在启动阶段失败并输出明确的兼容性错误，而不是在运行中静默降级

