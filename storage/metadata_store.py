# -*- coding: utf-8 -*-
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Optional

from storage.database import ensure_schema, get_connection


class MetadataStore:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        ensure_schema(db_path)

    def set(self, key: str, value: Any) -> None:
        conn = get_connection(self.db_path)
        conn.execute(
            "INSERT OR REPLACE INTO metadata(key, value) VALUES (?, ?)",
            (key, json.dumps(value)),
        )
        conn.commit()
        conn.close()

    def get(self, key: str, default: Optional[Any] = None) -> Any:
        conn = get_connection(self.db_path)
        cur = conn.execute("SELECT value FROM metadata WHERE key = ?", (key,))
        row = cur.fetchone()
        conn.close()
        if not row:
            return default
        return json.loads(row[0])

    def all(self) -> Dict[str, Any]:
        conn = get_connection(self.db_path)
        cur = conn.execute("SELECT key, value FROM metadata")
        data = {k: json.loads(v) for k, v in cur.fetchall()}
        conn.close()
        return data
