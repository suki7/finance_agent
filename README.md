# finance-agent

基于 Python 的多智能体 CLI 工具：采集美股热门主动/被动基金日收益，缓存到本地，并按日期生成报告后发送邮件。

## 快速开始

1. 创建并激活 Python 3.11+ 虚拟环境
2. 安装依赖

```bash
pip install -e .
```

3. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 填写 SMTP 等信息
```

4. 启动 CLI

```bash
python -m finance_agent
```

## CLI 示例

```text
report 2026-04-10
report 2026-04-10 --refresh
exit
```

也支持自然语言：

```text
请给我 2026-04-10 的报告并发送邮件
```

## 架构摘要

- `CoordinatorAgent`: 任务编排
- `IntentAgent`: 用户意图与日期解析
- `IngestionService`: 基金池构建 + 日收益采集
- `CacheService`: 本地缓存与幂等
- `ReportService`: 文本报告生成
- `EmailService`: 邮件发送、重试与审计
- `CoreAdapter`: 对 `format_agent-core` 的边界封装与健康检查
