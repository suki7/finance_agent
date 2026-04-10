"""Fund data ingestion service."""

from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import date, datetime
from typing import Callable

from finance_agent.config import AppConfig
from finance_agent.models import FundRecord, IngestionFailure, IngestionResult

HttpGet = Callable[[str, int], str]


@dataclass(slots=True)
class FundSymbol:
    symbol: str
    fund_type: str


def _default_http_get(url: str, timeout: int) -> str:
    with urllib.request.urlopen(url, timeout=timeout) as response:  # noqa: S310
        return response.read().decode("utf-8")


class IngestionService:
    def __init__(self, config: AppConfig, http_get: HttpGet | None = None):
        self.config = config
        self.http_get = http_get or _default_http_get

    def build_universe(self, trade_date: str) -> dict:
        active = self.config.active_funds[: self.config.top_n_active]
        passive = self.config.passive_funds[: self.config.top_n_passive]

        dynamic = self._load_dynamic_rankings()
        if dynamic:
            dynamic_active = dynamic.get("active", [])
            dynamic_passive = dynamic.get("passive", [])
            active = (dynamic_active + active)[: self.config.top_n_active]
            passive = (dynamic_passive + passive)[: self.config.top_n_passive]
            # Preserve order while de-duplicating.
            active = list(dict.fromkeys(active))
            passive = list(dict.fromkeys(passive))

        signature = "|".join(sorted(active + passive))
        version = hashlib.sha256(signature.encode("utf-8")).hexdigest()[:12]
        return {
            "trade_date": trade_date,
            "active": active,
            "passive": passive,
            "version": version,
            "generated_at": datetime.utcnow().isoformat(),
        }

    def _load_dynamic_rankings(self) -> dict | None:
        ranking_file = self.config.cache_root / "dynamic_rankings.json"
        if not ranking_file.exists():
            return None
        try:
            payload = json.loads(ranking_file.read_text(encoding="utf-8"))
            active = [str(item).upper() for item in payload.get("active", []) if str(item).strip()]
            passive = [str(item).upper() for item in payload.get("passive", []) if str(item).strip()]
            return {"active": active, "passive": passive}
        except Exception:  # noqa: BLE001
            return None

    def ingest(self, trade_date: str) -> IngestionResult:
        snapshot = self.build_universe(trade_date)
        records: list[FundRecord] = []
        failures: list[IngestionFailure] = []

        for symbol in snapshot["active"]:
            record, reason = self._fetch_for_symbol(symbol, "active", trade_date)
            if record:
                records.append(record)
            else:
                failures.append(IngestionFailure(fund_id=symbol, fund_type="active", reason=reason))

        for symbol in snapshot["passive"]:
            record, reason = self._fetch_for_symbol(symbol, "passive", trade_date)
            if record:
                records.append(record)
            else:
                failures.append(IngestionFailure(fund_id=symbol, fund_type="passive", reason=reason))

        return IngestionResult(records=records, failures=failures, universe_snapshot=snapshot)

    def _fetch_for_symbol(self, symbol: str, fund_type: str, trade_date: str) -> tuple[FundRecord | None, str]:
        backoff_seconds = [1, 3, 9]
        retries = max(1, self.config.max_retries)

        last_error = "unknown_error"
        for i in range(retries):
            if i > 0:
                time.sleep(backoff_seconds[min(i - 1, len(backoff_seconds) - 1)])
            try:
                daily_return = self._fetch_daily_return(symbol, trade_date)
                if daily_return is None:
                    return None, "non_trading_day_or_no_data"
                return (
                    FundRecord(
                        fund_id=symbol,
                        fund_name=symbol,
                        fund_type=fund_type,
                        trade_date=trade_date,
                        daily_return=daily_return,
                        source="yahoo_chart_api",
                        fetched_at=datetime.utcnow().isoformat(),
                    ),
                    "",
                )
            except urllib.error.URLError as exc:
                last_error = f"network_error:{exc.reason}"
            except Exception as exc:  # noqa: BLE001
                last_error = f"parse_error:{exc}"

        return None, last_error

    def _fetch_daily_return(self, symbol: str, trade_date: str) -> float | None:
        target_date = date.fromisoformat(trade_date)

        encoded_symbol = urllib.parse.quote(symbol)
        url = (
            f"https://query1.finance.yahoo.com/v8/finance/chart/{encoded_symbol}"
            "?interval=1d&range=1mo"
        )
        raw = self.http_get(url, self.config.request_timeout_seconds)
        payload = json.loads(raw)

        chart = payload.get("chart", {})
        result = chart.get("result") or []
        if not result:
            return None

        first = result[0]
        timestamps = first.get("timestamp") or []
        quotes = first.get("indicators", {}).get("quote", [])
        closes = quotes[0].get("close", []) if quotes else []
        if not timestamps or not closes:
            return None

        data_points: list[tuple[date, float]] = []
        for ts, close in zip(timestamps, closes):
            if close is None:
                continue
            trade_day = datetime.utcfromtimestamp(ts).date()
            data_points.append((trade_day, float(close)))

        data_points.sort(key=lambda item: item[0])
        if not data_points:
            return None

        target_idx = -1
        for idx, (d, _) in enumerate(data_points):
            if d == target_date:
                target_idx = idx
                break

        if target_idx <= 0:
            return None

        prev_close = data_points[target_idx - 1][1]
        curr_close = data_points[target_idx][1]
        if prev_close == 0:
            return None

        return (curr_close - prev_close) / prev_close
