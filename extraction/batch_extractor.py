# -*- coding: utf-8 -*-
from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Dict, List

from extraction.file_extractor import extract_file


def extract_batch(paths: List[Path]) -> Dict[str, Any]:
    started = time.time()
    all_records = []
    errors = []
    for path in paths:
        part = extract_file(path)
        all_records.extend(part.get("records", []))
        errors.extend(part.get("errors", []))
    ended = time.time()
    return {
        "extraction_job": "batch_extractor",
        "source": ",".join(str(p) for p in paths),
        "started": started,
        "completed": ended,
        "duration": round(ended - started, 4),
        "records": all_records,
        "records_extracted": len(all_records),
        "status": "FAILED" if errors else "COMPLETED",
        "errors": errors,
    }
