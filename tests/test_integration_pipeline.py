from pathlib import Path

from finance_agent.agents.coordinator import CoordinatorAgent
from finance_agent.agents.intent_agent import IntentAgent
from finance_agent.config import AppConfig
from finance_agent.integrations.core_adapter import CoreAdapter, CoreInfo
from finance_agent.models import FundRecord, IngestionResult
from finance_agent.services.cache_service import CacheService
from finance_agent.services.email_service import EmailService
from finance_agent.services.report_service import ReportService


class FakeCoreAdapter(CoreAdapter):
    def __init__(self):
        pass

    def ensure_compatible(self):
        return CoreInfo(True, "test", "ok")


class FakeIngestionService:
    def ingest(self, trade_date: str) -> IngestionResult:
        return IngestionResult(
            records=[
                FundRecord(
                    fund_id="SPY",
                    fund_name="SPY",
                    fund_type="passive",
                    trade_date=trade_date,
                    daily_return=0.01,
                    source="fake",
                    fetched_at="2026-04-10T00:00:00",
                )
            ],
            failures=[],
            universe_snapshot={"version": "fake"},
        )


class FakeEmailService(EmailService):
    def __init__(self):
        pass

    def send_report(self, trade_date: str, report_text: str, degraded: bool) -> bool:
        assert trade_date
        assert report_text
        _ = degraded
        return True


def build_config(tmp_path: Path) -> AppConfig:
    return AppConfig(
        project_root=tmp_path,
        cache_root=tmp_path / "cache",
        log_dir=tmp_path / "logs",
        top_n_active=20,
        top_n_passive=20,
        cache_ttl_hours=24,
        request_timeout_seconds=3,
        max_retries=2,
        format_agent_core_path=tmp_path,
        smtp_host="x",
        smtp_port=465,
        smtp_username="x",
        smtp_password="x",
        smtp_use_ssl=True,
        smtp_sender="x",
        smtp_recipient="x",
        active_funds=[],
        passive_funds=[],
    )


def test_pipeline_runs(tmp_path):
    cfg = build_config(tmp_path)
    coordinator = CoordinatorAgent(
        core_adapter=FakeCoreAdapter(),
        intent_agent=IntentAgent(),
        ingestion_service=FakeIngestionService(),
        cache_service=CacheService(cfg.cache_root, ttl_hours=cfg.cache_ttl_hours),
        report_service=ReportService(),
        email_service=FakeEmailService(),
        log_dir=cfg.log_dir,
    )

    result = coordinator.run("report 2026-04-10", progress=lambda _stage: None)
    assert result.success is True
    assert result.email_sent is True
    assert "美股基金日报" in result.report_text
