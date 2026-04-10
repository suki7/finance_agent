from datetime import datetime

from finance_agent.models import FundRecord, IngestionFailure
from finance_agent.services.cache_service import CacheService


def test_cache_save_and_load(tmp_path):
    cache = CacheService(tmp_path / "cache", ttl_hours=24)
    trade_date = "2026-04-10"
    records = [
        FundRecord(
            fund_id="SPY",
            fund_name="SPY",
            fund_type="passive",
            trade_date=trade_date,
            daily_return=0.0123,
            source="test",
            fetched_at=datetime.utcnow().isoformat(),
        )
    ]
    failures = [IngestionFailure(fund_id="QQQ", fund_type="passive", reason="timeout")]

    cache.save(trade_date, records, failures, {"version": "v1"}, reason="cache_miss")

    loaded_records, loaded_failures, metadata = cache.load(trade_date)
    assert len(loaded_records) == 1
    assert loaded_records[0].fund_id == "SPY"
    assert len(loaded_failures) == 1
    assert metadata["record_count"] == 1
    assert cache.is_cache_valid(trade_date) is True


def test_cache_idempotent_overwrite(tmp_path):
    cache = CacheService(tmp_path / "cache", ttl_hours=24)
    trade_date = "2026-04-10"

    first = [
        FundRecord(
            fund_id="SPY",
            fund_name="SPY",
            fund_type="passive",
            trade_date=trade_date,
            daily_return=0.01,
            source="test",
            fetched_at=datetime.utcnow().isoformat(),
        )
    ]
    second = [
        FundRecord(
            fund_id="SPY",
            fund_name="SPY",
            fund_type="passive",
            trade_date=trade_date,
            daily_return=0.02,
            source="test",
            fetched_at=datetime.utcnow().isoformat(),
        )
    ]

    cache.save(trade_date, first, [], {"version": "v1"}, reason="cache_miss")
    cache.save(trade_date, second, [], {"version": "v1"}, reason="cache_miss")

    loaded_records, _, _ = cache.load(trade_date)
    assert len(loaded_records) == 1
    assert loaded_records[0].daily_return == 0.02
