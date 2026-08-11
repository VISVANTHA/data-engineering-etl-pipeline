# -*- coding: utf-8 -*-
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Dict, List


def ingest_database(db_path: Path, query: str) -> Dict[str, Any]:
    records: List[Dict[str, Any]] = []
    errors: List[str] = []
    try:
        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        cur = conn.execute(query)
        records = [dict(row) for row in cur.fetchall()]
        conn.close()
    except Exception as exc:  # noqa: BLE001
        errors.append(str(exc))
    return {
        "source_type": "Database",
        "source": str(db_path),
        "records": records,
        "record_count": len(records),
        "errors": errors,
        "status": "FAILED" if errors else "COMPLETED",
    }
