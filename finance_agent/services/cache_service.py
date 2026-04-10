"""Local cache service for date-keyed fund data."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from finance_agent.models import FundRecord, IngestionFailure


class CacheService:
    def __init__(self, cache_root: Path, ttl_hours: int = 24):
        self.cache_root = cache_root
        self.ttl_hours = ttl_hours
        self.funds_root = self.cache_root / "funds"
        self.index_root = self.cache_root / "index"
        self.funds_root.mkdir(parents=True, exist_ok=True)
        self.index_root.mkdir(parents=True, exist_ok=True)

    def _date_funds_dir(self, trade_date: str) -> Path:
        return self.funds_root / trade_date

    def _date_index_file(self, trade_date: str) -> Path:
        return self.index_root / f"{trade_date}.json"

    def is_cache_valid(self, trade_date: str) -> bool:
        index_file = self._date_index_file(trade_date)
        funds_dir = self._date_funds_dir(trade_date)
        if not index_file.exists() or not funds_dir.exists():
            return False

        try:
            payload = json.loads(index_file.read_text(encoding="utf-8"))
            generated_at = datetime.fromisoformat(payload["generated_at"])
        except Exception:  # noqa: BLE001
            return False

        now = datetime.now(timezone.utc)
        if generated_at.tzinfo is None:
            generated_at = generated_at.replace(tzinfo=timezone.utc)

        return now - generated_at <= timedelta(hours=self.ttl_hours)

    def load(self, trade_date: str) -> tuple[list[FundRecord], list[IngestionFailure], dict[str, Any]]:
        funds_dir = self._date_funds_dir(trade_date)
        index_file = self._date_index_file(trade_date)

        if not funds_dir.exists() or not index_file.exists():
            return [], [], {}

        records: list[FundRecord] = []
        for path in sorted(funds_dir.glob("*.json")):
            payload = json.loads(path.read_text(encoding="utf-8"))
            records.append(FundRecord(**payload))

        metadata = json.loads(index_file.read_text(encoding="utf-8"))
        failures = [IngestionFailure(**item) for item in metadata.get("failures", [])]
        return records, failures, metadata

    def save(
        self,
        trade_date: str,
        records: list[FundRecord],
        failures: list[IngestionFailure],
        universe_snapshot: dict[str, Any],
        reason: str,
    ) -> dict[str, Any]:
        funds_dir = self._date_funds_dir(trade_date)
        funds_dir.mkdir(parents=True, exist_ok=True)

        for record in records:
            payload = record.to_dict()
            target = funds_dir / f"{record.fund_id}.json"
            target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

        metadata = {
            "trade_date": trade_date,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "reason": reason,
            "record_count": len(records),
            "failure_count": len(failures),
            "universe_snapshot": universe_snapshot,
            "failures": [f.to_dict() for f in failures],
        }
        self._date_index_file(trade_date).write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return metadata

    def clear_date(self, trade_date: str) -> None:
        funds_dir = self._date_funds_dir(trade_date)
        if funds_dir.exists():
            for file in funds_dir.glob("*.json"):
                file.unlink(missing_ok=True)
            funds_dir.rmdir()
        self._date_index_file(trade_date).unlink(missing_ok=True)
