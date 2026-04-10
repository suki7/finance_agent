"""Intent parsing for CLI / natural language input."""

from __future__ import annotations

import re
from datetime import date

from finance_agent.models import IntentResult

DATE_PATTERN = re.compile(r"(\d{4}-\d{2}-\d{2})")


class IntentAgent:
    REPORT_KEYWORDS = ("report", "报告", "日报")
    REFRESH_KEYWORDS = ("--refresh", "refresh", "强制刷新", "重拉", "重新抓取")

    def parse(self, user_input: str) -> IntentResult:
        text = user_input.strip()
        lowered = text.lower()

        is_report = any(keyword in lowered for keyword in self.REPORT_KEYWORDS) or bool(DATE_PATTERN.search(text))
        if not is_report:
            return IntentResult(is_report_request=False, trade_date=None, error="未识别为报告请求")

        matched = DATE_PATTERN.search(text)
        if not matched:
            return IntentResult(is_report_request=True, trade_date=None, error="请提供 YYYY-MM-DD 日期")

        trade_date = matched.group(1)
        try:
            date.fromisoformat(trade_date)
        except ValueError:
            return IntentResult(is_report_request=True, trade_date=None, error="日期格式非法，请使用 YYYY-MM-DD")

        refresh = any(keyword in lowered for keyword in self.REFRESH_KEYWORDS)
        return IntentResult(is_report_request=True, trade_date=trade_date, refresh=refresh, error=None)
