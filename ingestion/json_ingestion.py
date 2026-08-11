# -*- coding: utf-8 -*-
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


def ingest_json(path: Path) -> Dict[str, Any]:
    records: List[Dict[str, Any]] = []
    errors: List[str] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            records = data
        elif isinstance(data, dict):
            records = [data]
        else:
            errors.append("Unsupported JSON root type")
    except Exception as exc:  # noqa: BLE001
        errors.append(str(exc))
    return {
        "source_type": "JSON",
        "source": str(path),
        "records": records,
        "record_count": len(records),
        "errors": errors,
        "status": "FAILED" if errors else "COMPLETED",
    }
