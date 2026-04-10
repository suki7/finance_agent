"""CLI entrypoint for finance-agent."""

from __future__ import annotations

import argparse
from pathlib import Path

from dotenv import load_dotenv

from finance_agent.agents.coordinator import CoordinatorAgent
from finance_agent.agents.intent_agent import IntentAgent
from finance_agent.config import AppConfig
from finance_agent.integrations.core_adapter import CoreAdapter
from finance_agent.services.cache_service import CacheService
from finance_agent.services.email_service import EmailService
from finance_agent.services.ingestion_service import IngestionService
from finance_agent.services.report_service import ReportService


def _create_agent() -> CoordinatorAgent:
    load_dotenv(override=False)
    config = AppConfig.load(Path.cwd())

    return CoordinatorAgent(
        core_adapter=CoreAdapter(config.format_agent_core_path),
        intent_agent=IntentAgent(),
        ingestion_service=IngestionService(config),
        cache_service=CacheService(config.cache_root, ttl_hours=config.cache_ttl_hours),
        report_service=ReportService(),
        email_service=EmailService(config, audit_log_dir=config.log_dir),
        log_dir=config.log_dir,
    )


def _run_once(agent: CoordinatorAgent, command: str) -> int:
    result = agent.run(command, progress=lambda stage: print(f"[阶段] {stage}"))

    if result.trade_date:
        print(f"[日期] {result.trade_date}")
    print(f"[缓存命中] {'是' if result.cache_hit else '否'}")
    print(f"[邮件发送] {'成功' if result.email_sent else '失败'}")

    if result.warnings:
        for warning in result.warnings:
            print(f"[警告] {warning}")
    if result.errors:
        for error in result.errors:
            print(f"[错误] {error}")
        if result.trade_date:
            print(f"[建议] 可重试命令: report {result.trade_date} --refresh")

    print("\n====== 报告正文 ======")
    print(result.report_text)
    print("=====================\n")
    return 0 if result.success else 1


def _run_interactive(agent: CoordinatorAgent) -> int:
    print("finance-agent CLI 已启动。输入示例: report 2026-04-10 [--refresh]")
    print("输入 exit 退出。")

    while True:
        try:
            command = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n已退出。")
            return 0

        if not command:
            continue
        if command.lower() in {"exit", "quit", "q"}:
            print("已退出。")
            return 0

        _run_once(agent, command)


def main() -> None:
    parser = argparse.ArgumentParser(description="finance-agent CLI")
    parser.add_argument("command", nargs="*", help="One-shot command, e.g. report 2026-04-10")
    args = parser.parse_args()

    agent = _create_agent()

    if args.command:
        raise SystemExit(_run_once(agent, " ".join(args.command)))
    raise SystemExit(_run_interactive(agent))


if __name__ == "__main__":
    main()
