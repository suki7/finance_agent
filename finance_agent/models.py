"""Core models used by finance-agent."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class FundRecord:
    fund_id: str
    fund_name: str
    fund_type: str
    trade_date: str
    daily_return: float
    source: str
    fetched_at: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class IngestionFailure:
    fund_id: str
    fund_type: str
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class IngestionResult:
    records: list[FundRecord] = field(default_factory=list)
    failures: list[IngestionFailure] = field(default_factory=list)
    universe_snapshot: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class IntentResult:
    is_report_request: bool
    trade_date: str | None
    refresh: bool = False
    error: str | None = None


@dataclass(slots=True)
class PipelineResult:
    success: bool
    trade_date: str | None
    report_text: str
    cache_hit: bool
    email_sent: bool
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    generated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
