"""Adapter boundary for format_agent-core reuse."""

from __future__ import annotations

import importlib
import sys
from dataclasses import dataclass
from pathlib import Path

from finance_agent.errors import CoreCompatibilityError


@dataclass(slots=True)
class CoreInfo:
    available: bool
    version: str
    message: str


class CoreAdapter:
    """Integration boundary with /format_agent-core.

    This adapter only exposes health and importability checks in v1,
    while keeping a strict boundary for future runtime integration.
    """

    def __init__(self, core_path: Path):
        self.core_path = core_path
        self._loaded = False
        self._core_info = CoreInfo(False, "unknown", "not_checked")

    def check_health(self) -> CoreInfo:
        if self._loaded:
            return self._core_info

        if not self.core_path.exists():
            self._core_info = CoreInfo(False, "unknown", f"core path does not exist: {self.core_path}")
            self._loaded = True
            return self._core_info

        if str(self.core_path) not in sys.path:
            sys.path.insert(0, str(self.core_path))

        try:
            module = importlib.import_module("openjiuwen")
            version = getattr(module, "__version__", "unknown")
            self._core_info = CoreInfo(True, version, "core import success")
        except Exception as exc:  # noqa: BLE001
            self._core_info = CoreInfo(False, "unknown", f"core import failed: {exc}")

        self._loaded = True
        return self._core_info

    def ensure_compatible(self) -> CoreInfo:
        info = self.check_health()
        if not info.available:
            raise CoreCompatibilityError("CORE_NOT_AVAILABLE", info.message)
        return info
