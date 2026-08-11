# -*- coding: utf-8 -*-
from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Dict

from ingestion.json_ingestion import ingest_json
from ingestion.csv_ingestion import ingest_csv


def extract_file(path: Path) -> Dict[str, Any]:
    started = time.time()
    if path.suffix.lower() == ".csv":
        result = ingest_csv(path)
    else:
        result = ingest_json(path)
    ended = time.time()
    return {
        "extraction_job": "file_extractor",
        "source": str(path),
        "started": started,
        "completed": ended,
        "duration": round(ended - started, 4),
        "records": result.get("records", []),
        "records_extracted": result.get("record_count", 0),
        "status": result.get("status", "FAILED"),
        "errors": result.get("errors", []),
    }
