from finance_agent.models import FundRecord
from finance_agent.services.report_service import ReportService


def test_report_contains_required_sections():
    service = ReportService()
    records = [
        FundRecord(
            fund_id="SPY",
            fund_name="SPY",
            fund_type="passive",
            trade_date="2026-04-10",
            daily_return=0.01,
            source="test",
            fetched_at="2026-04-10T00:00:00",
        ),
        FundRecord(
            fund_id="FBGRX",
            fund_name="FBGRX",
            fund_type="active",
            trade_date="2026-04-10",
            daily_return=0.02,
            source="test",
            fetched_at="2026-04-10T00:00:00",
        ),
    ]
    text = service.generate("2026-04-10", records, [], cache_hit=True)
    assert "一、主动基金摘要" in text
    assert "二、被动基金摘要" in text
    assert "免责声明" in text


def test_report_core_stats_deterministic():
    service = ReportService()
    records = [
        FundRecord(
            fund_id="A",
            fund_name="A",
            fund_type="active",
            trade_date="2026-04-10",
            daily_return=0.03,
            source="test",
            fetched_at="2026-04-10T00:00:00",
        ),
        FundRecord(
            fund_id="B",
            fund_name="B",
            fund_type="passive",
            trade_date="2026-04-10",
            daily_return=-0.01,
            source="test",
            fetched_at="2026-04-10T00:00:00",
        ),
    ]
    text1 = service.generate("2026-04-10", records, [], cache_hit=False)
    text2 = service.generate("2026-04-10", records, [], cache_hit=False)

    def normalize(text: str) -> str:
        return "\n".join([line for line in text.splitlines() if not line.startswith("生成时间")])

    assert normalize(text1) == normalize(text2)
