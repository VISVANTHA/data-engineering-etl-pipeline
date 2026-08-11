# -*- coding: utf-8 -*-
from __future__ import annotations

import time
from typing import Any, Dict

from ingestion.api_ingestion import ingest_api


def extract_api(url: str) -> Dict[str, Any]:
    started = time.time()
    result = ingest_api(url)
    ended = time.time()
    return {
        "extraction_job": "api_extractor",
        "source": url,
        "started": started,
        "completed": ended,
        "duration": round(ended - started, 4),
        "records": result.get("records", []),
        "records_extracted": result.get("record_count", 0),
        "status": result.get("status", "FAILED"),
        "errors": result.get("errors", []),
    }
