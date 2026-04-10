from pathlib import Path

import pytest

from finance_agent.config import AppConfig
from finance_agent.errors import PermanentEmailError
from finance_agent.services.email_service import EmailService


class DummySMTP:
    attempts = 0

    def __init__(self, *_args, **_kwargs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def login(self, *_args, **_kwargs):
        return None

    def send_message(self, _message):
        DummySMTP.attempts += 1
        return None


def build_config(tmp_path: Path) -> AppConfig:
    return AppConfig(
        project_root=tmp_path,
        cache_root=tmp_path / "cache",
        log_dir=tmp_path / "logs",
        top_n_active=20,
        top_n_passive=20,
        cache_ttl_hours=24,
        request_timeout_seconds=3,
        max_retries=2,
        format_agent_core_path=tmp_path,
        smtp_host="smtp.163.com",
        smtp_port=465,
        smtp_username="abc@163.com",
        smtp_password="pwd",
        smtp_use_ssl=True,
        smtp_sender="abc@163.com",
        smtp_recipient="15005014107@163.com",
        active_funds=[],
        passive_funds=[],
    )


def test_email_success_and_audit(tmp_path):
    DummySMTP.attempts = 0
    service = EmailService(build_config(tmp_path), tmp_path / "logs", smtp_cls=DummySMTP)

    sent = service.send_report("2026-04-10", "hello", degraded=False)
    assert sent is True
    assert DummySMTP.attempts == 1
    assert (tmp_path / "logs" / "email_audit.jsonl").exists()


def test_email_missing_config_raises(tmp_path):
    cfg = build_config(tmp_path)
    cfg.smtp_host = ""
    service = EmailService(cfg, tmp_path / "logs", smtp_cls=DummySMTP)

    with pytest.raises(PermanentEmailError):
        service.send_report("2026-04-10", "hello", degraded=False)
