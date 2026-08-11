# -*- coding: utf-8 -*-
from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Dict

from ingestion.database_ingestion import ingest_database


def extract_database(db_path: Path, query: str) -> Dict[str, Any]:
    started = time.time()
    result = ingest_database(db_path, query)
    ended = time.time()
    return {
        "extraction_job": "database_extractor",
        "source": str(db_path),
        "started": started,
        "completed": ended,
        "duration": round(ended - started, 4),
        "records": result.get("records", []),
        "records_extracted": result.get("record_count", 0),
        "status": result.get("status", "FAILED"),
        "errors": result.get("errors", []),
    }
