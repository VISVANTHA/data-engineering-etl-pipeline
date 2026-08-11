# -*- coding: utf-8 -*-
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict


def check_health(storage_path: Path, version_validation: str = "passed") -> Dict[str, Any]:
    storage_ok = True
    try:
        storage_path.mkdir(parents=True, exist_ok=True)
        probe = storage_path / ".health"
        probe.write_text("ok", encoding="utf-8")
    except Exception:  # noqa: BLE001
        storage_ok = False
    status = "healthy" if storage_ok and version_validation == "passed" else "degraded"
    return {
        "status": status,
        "backend": "running",
        "storage": "available" if storage_ok else "unavailable",
        "pipeline_engine": "available",
        "version_validation": version_validation,
    }
