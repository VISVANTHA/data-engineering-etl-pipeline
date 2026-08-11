# -*- coding: utf-8 -*-
from __future__ import annotations

import sqlite3
from pathlib import Path


def get_connection(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(str(db_path))


def ensure_schema(db_path: Path) -> None:
    conn = get_connection(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS metadata (
            key TEXT PRIMARY KEY,
            value TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS checkpoints (
            pipeline_id TEXT,
            stage TEXT,
            payload TEXT,
            updated_at REAL,
            PRIMARY KEY (pipeline_id, stage)
        )
        """
    )
    conn.commit()
    conn.close()
