# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path
from typing import Any, Dict, List


def load_to_database(records: List[Dict[str, Any]], db_path: Path, table: str) -> Dict[str, Any]:
    started = time.time()
    errors = []
    loaded = 0
    try:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(db_path))
        conn.execute(
            "CREATE TABLE IF NOT EXISTS %s (id INTEGER PRIMARY KEY AUTOINCREMENT, payload TEXT)"
            % table
        )
        for row in records:
            conn.execute(
                "INSERT INTO %s (payload) VALUES (?)" % table,
                (json.dumps(row),),
            )
            loaded += 1
        conn.commit()
        conn.close()
    except Exception as exc:  # noqa: BLE001
        errors.append(str(exc))
    ended = time.time()
    return {
        "destination": str(db_path) + ":" + table,
        "destination_type": "Database",
        "records_loaded": loaded,
        "started": started,
        "completed": ended,
        "status": "FAILED" if errors else "COMPLETED",
        "errors": errors,
    }
