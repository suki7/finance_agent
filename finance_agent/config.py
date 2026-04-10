"""Runtime configuration handling."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


DEFAULT_ACTIVE_FUNDS = [
    "FBGRX", "AGTHX", "FCNTX", "TRBCX", "PRNHX",
    "ANCFX", "DODGX", "FSELX", "CWGIX", "VWUSX",
    "VWENX", "FDGRX", "TROWX", "PRCOX", "VPMAX",
    "ARTGX", "NEWFX", "JENSX", "YACKX", "THICX",
]
DEFAULT_PASSIVE_FUNDS = [
    "SPY", "IVV", "VOO", "VTI", "QQQ",
    "IWM", "DIA", "SCHX", "VUG", "VTV",
    "IWF", "IWD", "XLK", "XLF", "XLE",
    "VNQ", "VEA", "VWO", "BND", "AGG",
]


@dataclass(slots=True)
class AppConfig:
    project_root: Path
    cache_root: Path
    log_dir: Path
    top_n_active: int
    top_n_passive: int
    cache_ttl_hours: int
    request_timeout_seconds: int
    max_retries: int
    format_agent_core_path: Path
    smtp_host: str
    smtp_port: int
    smtp_username: str
    smtp_password: str
    smtp_use_ssl: bool
    smtp_sender: str
    smtp_recipient: str
    active_funds: list[str]
    passive_funds: list[str]

    @staticmethod
    def _get_int(name: str, default: int) -> int:
        raw = os.getenv(name, str(default)).strip()
        try:
            return int(raw)
        except ValueError:
            return default

    @staticmethod
    def _get_bool(name: str, default: bool) -> bool:
        raw = os.getenv(name)
        if raw is None:
            return default
        return raw.strip().lower() in {"1", "true", "yes", "on"}

    @staticmethod
    def _get_list(name: str, default: list[str]) -> list[str]:
        raw = os.getenv(name, "").strip()
        if not raw:
            return list(default)
        return [item.strip().upper() for item in raw.split(",") if item.strip()]

    @classmethod
    def load(cls, project_root: Path | None = None) -> "AppConfig":
        root = project_root or Path.cwd()
        cache_root = Path(os.getenv("CACHE_ROOT", root / "cache")).expanduser()
        log_dir = Path(os.getenv("LOG_DIR", root / "logs")).expanduser()

        return cls(
            project_root=root,
            cache_root=cache_root,
            log_dir=log_dir,
            top_n_active=cls._get_int("TOP_N_ACTIVE", 20),
            top_n_passive=cls._get_int("TOP_N_PASSIVE", 20),
            cache_ttl_hours=cls._get_int("CACHE_TTL_HOURS", 24),
            request_timeout_seconds=cls._get_int("REQUEST_TIMEOUT_SECONDS", 8),
            max_retries=cls._get_int("MAX_RETRIES", 3),
            format_agent_core_path=Path(
                os.getenv("FORMAT_AGENT_CORE_PATH", "/Users/mac/Downloads/HUAWEI/project/format_agent-core")
            ).expanduser(),
            smtp_host=os.getenv("SMTP_HOST", "").strip(),
            smtp_port=cls._get_int("SMTP_PORT", 465),
            smtp_username=os.getenv("SMTP_USERNAME", "").strip(),
            smtp_password=os.getenv("SMTP_PASSWORD", "").strip(),
            smtp_use_ssl=cls._get_bool("SMTP_USE_SSL", True),
            smtp_sender=os.getenv("SMTP_SENDER", "").strip(),
            smtp_recipient=os.getenv("SMTP_RECIPIENT", "15005014107@163.com").strip(),
            active_funds=cls._get_list("ACTIVE_FUNDS", DEFAULT_ACTIVE_FUNDS),
            passive_funds=cls._get_list("PASSIVE_FUNDS", DEFAULT_PASSIVE_FUNDS),
        )
