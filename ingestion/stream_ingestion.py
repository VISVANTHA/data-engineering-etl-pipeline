# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any, Dict, Iterable, List


def ingest_stream(events: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
    records: List[Dict[str, Any]] = list(events)
    return {
        "source_type": "Stream",
        "source": "in-memory-stream",
        "records": records,
        "record_count": len(records),
        "errors": [],
        "status": "COMPLETED",
    }
