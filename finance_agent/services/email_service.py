"""Email delivery service."""

from __future__ import annotations

import json
import smtplib
import ssl
import time
from datetime import datetime, timezone
from email.mime.text import MIMEText
from pathlib import Path
from typing import Any, Type

from finance_agent.config import AppConfig
from finance_agent.errors import PermanentEmailError, TemporaryEmailError


class EmailService:
    def __init__(self, config: AppConfig, audit_log_dir: Path, smtp_cls: Type[Any] | None = None):
        self.config = config
        self.audit_log_dir = audit_log_dir
        self.audit_log_dir.mkdir(parents=True, exist_ok=True)
        self.audit_file = self.audit_log_dir / "email_audit.jsonl"
        self.smtp_cls = smtp_cls

    def send_report(self, trade_date: str, report_text: str, degraded: bool) -> bool:
        self._validate_config()

        subject_status = "降级" if degraded else "成功"
        subject = f"[基金日报][{subject_status}] {trade_date}"
        message = MIMEText(report_text, _subtype="plain", _charset="utf-8")
        message["Subject"] = subject
        message["From"] = self.config.smtp_sender
        message["To"] = self.config.smtp_recipient

        retries = max(1, self.config.max_retries)
        backoff_seconds = [1, 3, 9]

        error_text = ""
        for i in range(retries):
            if i > 0:
                time.sleep(backoff_seconds[min(i - 1, len(backoff_seconds) - 1)])
            try:
                self._send_message(message)
                self._write_audit(trade_date, "success", retries=i, error="")
                return True
            except PermanentEmailError as exc:
                self._write_audit(trade_date, "failed", retries=i, error=exc.message)
                raise
            except TemporaryEmailError as exc:
                error_text = exc.message

        self._write_audit(trade_date, "failed", retries=retries, error=error_text)
        return False

    def _send_message(self, message: MIMEText) -> None:
        smtp_cls = self.smtp_cls or (smtplib.SMTP_SSL if self.config.smtp_use_ssl else smtplib.SMTP)
        try:
            if self.config.smtp_use_ssl:
                with smtp_cls(self.config.smtp_host, self.config.smtp_port, context=ssl.create_default_context()) as server:
                    server.login(self.config.smtp_username, self.config.smtp_password)
                    server.send_message(message)
            else:
                with smtp_cls(self.config.smtp_host, self.config.smtp_port, timeout=self.config.request_timeout_seconds) as server:
                    server.starttls(context=ssl.create_default_context())
                    server.login(self.config.smtp_username, self.config.smtp_password)
                    server.send_message(message)
        except smtplib.SMTPAuthenticationError as exc:
            raise PermanentEmailError("EMAIL_AUTH_FAILED", f"SMTP auth failed: {exc}") from exc
        except smtplib.SMTPRecipientsRefused as exc:
            raise PermanentEmailError("EMAIL_RECIPIENT_INVALID", f"SMTP recipient refused: {exc}") from exc
        except smtplib.SMTPException as exc:
            raise TemporaryEmailError("EMAIL_SMTP_TEMP", f"SMTP temporary error: {exc}") from exc
        except OSError as exc:
            raise TemporaryEmailError("EMAIL_NETWORK_TEMP", f"Email network error: {exc}") from exc

    def _validate_config(self) -> None:
        required = {
            "SMTP_HOST": self.config.smtp_host,
            "SMTP_USERNAME": self.config.smtp_username,
            "SMTP_PASSWORD": self.config.smtp_password,
            "SMTP_SENDER": self.config.smtp_sender,
            "SMTP_RECIPIENT": self.config.smtp_recipient,
        }
        missing = [key for key, value in required.items() if not value]
        if missing:
            raise PermanentEmailError("EMAIL_CONFIG_MISSING", f"Missing email config: {', '.join(missing)}")

    def _write_audit(self, trade_date: str, status: str, retries: int, error: str) -> None:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "trade_date": trade_date,
            "recipient": self.config.smtp_recipient,
            "status": status,
            "retry_count": retries,
            "error": error,
            "smtp_user": self._redact(self.config.smtp_username),
        }
        with self.audit_file.open("a", encoding="utf-8") as fp:
            fp.write(json.dumps(payload, ensure_ascii=False) + "\n")

    @staticmethod
    def _redact(text: str) -> str:
        if not text:
            return ""
        if len(text) <= 4:
            return "****"
        return text[:2] + "***" + text[-2:]
