# -*- coding: utf-8 -*-
from __future__ import annotations

import csv
from pathlib import Path
from typing import Any, Dict, List


def ingest_csv(path: Path) -> Dict[str, Any]:
    records: List[Dict[str, Any]] = []
    errors: List[str] = []
    try:
        with path.open(newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                records.append(dict(row))
    except Exception as exc:  # noqa: BLE001
        errors.append(str(exc))
    return {
        "source_type": "CSV",
        "source": str(path),
        "records": records,
        "record_count": len(records),
        "errors": errors,
        "status": "FAILED" if errors else "COMPLETED",
    }
