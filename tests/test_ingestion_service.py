import json
from datetime import datetime, timezone
from pathlib import Path

from finance_agent.config import AppConfig
from finance_agent.services.ingestion_service import IngestionService


def _ts(day: str) -> int:
    return int(datetime.fromisoformat(day).replace(tzinfo=timezone.utc).timestamp())


def build_config(tmp_path: Path) -> AppConfig:
    return AppConfig(
        project_root=tmp_path,
        cache_root=tmp_path / "cache",
        log_dir=tmp_path / "logs",
        top_n_active=2,
        top_n_passive=2,
        cache_ttl_hours=24,
        request_timeout_seconds=3,
        max_retries=1,
        format_agent_core_path=tmp_path,
        smtp_host="x",
        smtp_port=465,
        smtp_username="x",
        smtp_password="x",
        smtp_use_ssl=True,
        smtp_sender="x",
        smtp_recipient="x",
        active_funds=["AAA", "BBB"],
        passive_funds=["CCC", "DDD"],
    )


def test_dynamic_universe_priority(tmp_path):
    cfg = build_config(tmp_path)
    cfg.cache_root.mkdir(parents=True, exist_ok=True)
    ranking_file = cfg.cache_root / "dynamic_rankings.json"
    ranking_file.write_text(json.dumps({"active": ["ZZZ"], "passive": ["YYY"]}), encoding="utf-8")

    service = IngestionService(cfg, http_get=lambda _url, _timeout: "{}")
    universe = service.build_universe("2026-04-10")

    assert universe["active"][0] == "ZZZ"
    assert universe["passive"][0] == "YYY"


def test_daily_return_parsing(tmp_path):
    cfg = build_config(tmp_path)
    payload = {
        "chart": {
            "result": [
                {
                    "timestamp": [_ts("2026-04-09"), _ts("2026-04-10")],
                    "indicators": {"quote": [{"close": [100.0, 101.5]}]},
                }
            ]
        }
    }

    service = IngestionService(cfg, http_get=lambda _url, _timeout: json.dumps(payload))
    value = service._fetch_daily_return("SPY", "2026-04-10")
    assert value is not None
    assert round(value, 4) == 0.015
