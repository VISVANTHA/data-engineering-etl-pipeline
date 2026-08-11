# -*- coding: utf-8 -*-
from __future__ import annotations

import json
from typing import Any, Dict, List
from urllib.request import urlopen


def ingest_api(url: str) -> Dict[str, Any]:
    records: List[Dict[str, Any]] = []
    errors: List[str] = []
    try:
        with urlopen(url, timeout=10) as resp:  # noqa: S310
            data = json.loads(resp.read().decode("utf-8"))
        if isinstance(data, list):
            records = data
        elif isinstance(data, dict) and "records" in data:
            records = list(data["records"])
        elif isinstance(data, dict):
            records = [data]
    except Exception as exc:  # noqa: BLE001
        errors.append(str(exc))
    return {
        "source_type": "API",
        "source": url,
        "records": records,
        "record_count": len(records),
        "errors": errors,
        "status": "FAILED" if errors else "COMPLETED",
    }
