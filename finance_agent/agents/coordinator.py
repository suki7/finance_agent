"""Coordinator agent orchestrating end-to-end workflow."""

from __future__ import annotations

from typing import Callable

from finance_agent.agents.intent_agent import IntentAgent
from finance_agent.errors import AppError, PermanentEmailError
from finance_agent.integrations.core_adapter import CoreAdapter
from finance_agent.logging_utils import setup_logging
from finance_agent.models import PipelineResult
from finance_agent.services.cache_service import CacheService
from finance_agent.services.email_service import EmailService
from finance_agent.services.ingestion_service import IngestionService
from finance_agent.services.report_service import ReportService

ProgressFn = Callable[[str], None]


class CoordinatorAgent:
    def __init__(
        self,
        core_adapter: CoreAdapter,
        intent_agent: IntentAgent,
        ingestion_service: IngestionService,
        cache_service: CacheService,
        report_service: ReportService,
        email_service: EmailService,
        log_dir,
    ):
        self.core_adapter = core_adapter
        self.intent_agent = intent_agent
        self.ingestion_service = ingestion_service
        self.cache_service = cache_service
        self.report_service = report_service
        self.email_service = email_service
        self.logger = setup_logging(log_dir)

    def run(self, user_input: str, progress: ProgressFn | None = None) -> PipelineResult:
        progress = progress or (lambda _: None)
        warnings: list[str] = []
        errors: list[str] = []

        try:
            progress("解析用户意图")
            intent = self.intent_agent.parse(user_input)
            if not intent.is_report_request:
                return PipelineResult(
                    success=False,
                    trade_date=None,
                    report_text="当前仅支持日期报告请求，例如: report 2026-04-10",
                    cache_hit=False,
                    email_sent=False,
                    warnings=warnings,
                    errors=[intent.error or "invalid_intent"],
                )
            if not intent.trade_date:
                return PipelineResult(
                    success=False,
                    trade_date=None,
                    report_text=intent.error or "请提供报告日期",
                    cache_hit=False,
                    email_sent=False,
                    warnings=warnings,
                    errors=[intent.error or "missing_date"],
                )

            trade_date = intent.trade_date

            progress("检查 format_agent-core 兼容性")
            info = self.core_adapter.ensure_compatible()
            self.logger.info("core health: available=%s version=%s", info.available, info.version)

            cache_hit = False
            if not intent.refresh and self.cache_service.is_cache_valid(trade_date):
                progress("命中缓存，读取本地数据")
                records, failures, metadata = self.cache_service.load(trade_date)
                cache_hit = True
                self.logger.info("cache hit for %s, metadata=%s", trade_date, metadata)
            else:
                progress("采集基金数据")
                ingestion_result = self.ingestion_service.ingest(trade_date)
                records = ingestion_result.records
                failures = ingestion_result.failures

                reason = "force_refresh" if intent.refresh else "cache_miss"
                progress("写入本地缓存")
                metadata = self.cache_service.save(
                    trade_date,
                    records,
                    failures,
                    ingestion_result.universe_snapshot,
                    reason=reason,
                )
                self.logger.info("cache write for %s, metadata=%s", trade_date, metadata)

            degraded = len(failures) > 0
            if degraded:
                warnings.append(f"数据存在 {len(failures)} 条失败记录")

            progress("生成文字报告")
            report = self.report_service.generate(
                trade_date,
                records,
                failures,
                cache_hit=cache_hit,
            )

            progress("发送邮件")
            email_sent = self.email_service.send_report(trade_date, report, degraded=degraded)
            if not email_sent:
                errors.append("邮件发送失败，请检查日志并稍后重试")

            success = email_sent
            return PipelineResult(
                success=success,
                trade_date=trade_date,
                report_text=report,
                cache_hit=cache_hit,
                email_sent=email_sent,
                warnings=warnings,
                errors=errors,
            )

        except PermanentEmailError as exc:
            errors.append(f"{exc.code}: {exc.message}")
        except AppError as exc:
            errors.append(f"{exc.code}: {exc.message}")
        except Exception as exc:  # noqa: BLE001
            errors.append(f"UNEXPECTED_ERROR: {exc}")

        return PipelineResult(
            success=False,
            trade_date=None,
            report_text="任务失败，请查看错误信息。",
            cache_hit=False,
            email_sent=False,
            warnings=warnings,
            errors=errors,
        )
