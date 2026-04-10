# CLI Smoke Test

## Test Date

- Executed at: 2026-04-10 (Asia/Shanghai)

## Command

```bash
ACTIVE_FUNDS=SPY PASSIVE_FUNDS=QQQ TOP_N_ACTIVE=1 TOP_N_PASSIVE=1 MAX_RETRIES=1 \
REQUEST_TIMEOUT_SECONDS=3 SMTP_HOST=127.0.0.1 SMTP_PORT=1 SMTP_USERNAME=test \
SMTP_PASSWORD=test SMTP_SENDER=test@local SMTP_RECIPIENT=15005014107@163.com \
python -m finance_agent "report 2026-04-10"
```

## Result

- CLI process starts successfully.
- Stage progress is displayed (`解析用户意图` -> `发送邮件`).
- Report text is generated and printed.
- With sandbox network restrictions, ingestion and email delivery fail as expected and errors are surfaced clearly.

## Raw Output

See [cli_smoke_test_output.txt](./cli_smoke_test_output.txt).
