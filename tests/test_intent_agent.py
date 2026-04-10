from finance_agent.agents.intent_agent import IntentAgent


def test_parse_report_command():
    agent = IntentAgent()
    result = agent.parse("report 2026-04-10 --refresh")
    assert result.is_report_request is True
    assert result.trade_date == "2026-04-10"
    assert result.refresh is True


def test_parse_natural_language():
    agent = IntentAgent()
    result = agent.parse("请把2026-04-09的报告发我")
    assert result.is_report_request is True
    assert result.trade_date == "2026-04-09"


def test_parse_invalid_without_date():
    agent = IntentAgent()
    result = agent.parse("请给我今日报告")
    assert result.is_report_request is True
    assert result.trade_date is None
    assert "YYYY-MM-DD" in (result.error or "")
