# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict

from storage.database import ensure_schema, get_connection


class CheckpointStore:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        ensure_schema(db_path)

    def save(self, pipeline_id: str, stage: str, payload: Dict[str, Any]) -> None:
        conn = get_connection(self.db_path)
        conn.execute(
            "INSERT OR REPLACE INTO checkpoints(pipeline_id, stage, payload, updated_at) VALUES (?, ?, ?, ?)",
            (pipeline_id, stage, json.dumps(payload), time.time()),
        )
        conn.commit()
        conn.close()

    def load(self, pipeline_id: str) -> Dict[str, Any]:
        conn = get_connection(self.db_path)
        cur = conn.execute(
            "SELECT stage, payload FROM checkpoints WHERE pipeline_id = ?",
            (pipeline_id,),
        )
        data = {stage: json.loads(payload) for stage, payload in cur.fetchall()}
        conn.close()
        return data
