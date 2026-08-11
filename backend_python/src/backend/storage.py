# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List

from backend.version_info import repo_root


class RuntimeStore:
    def __init__(self) -> None:
        self.root = repo_root()
        self.runtime = self.root / "storage" / "runtime"
        self.runtime.mkdir(parents=True, exist_ok=True)
        self.state_path = self.runtime / "state.json"
        self.state = self._load()

    def _load(self) -> Dict[str, Any]:
        if self.state_path.exists():
            return json.loads(self.state_path.read_text(encoding="utf-8"))
        return {
            "pipelines": {},
            "jobs": [],
            "sources": [],
            "extractions": [],
            "transformations": [],
            "data_quality": [],
            "loads": [],
            "monitoring": {},
            "metrics": {},
            "failures": [],
        }

    def save(self) -> None:
        self.state_path.write_text(json.dumps(self.state, indent=2) + "\n", encoding="utf-8")

    def ensure_pipelines(self) -> None:
        defs = json.loads(
            (self.root / "pipelines" / "pipeline_definitions.json").read_text(encoding="utf-8")
        )
        for p in defs["pipelines"]:
            pid = p["id"]
            existing = self.state["pipelines"].get(pid, {})
            self.state["pipelines"][pid] = {
                "pipeline_id": pid,
                "name": p["name"],
                "type": p.get("type", "batch"),
                "status": existing.get("status", "IDLE"),
                "schedule": p.get("schedule"),
                "last_run": existing.get("last_run"),
                "next_run": existing.get("next_run"),
                "duration": existing.get("duration"),
                "records_processed": existing.get("records_processed", 0),
                "records_loaded": existing.get("records_loaded", 0),
                "entity": p.get("entity"),
                "source": p.get("source"),
                "depends_on": p.get("depends_on", []),
                "stages": existing.get("stages", []),
            }
        if not self.state["sources"]:
            self.state["sources"] = [
                {
                    "source_name": "customers_json",
                    "source_type": "JSON",
                    "connection_status": "connected",
                    "last_extraction": None,
                    "records_extracted": 0,
                    "status": "READY",
                },
                {
                    "source_name": "products_json",
                    "source_type": "JSON",
                    "connection_status": "connected",
                    "last_extraction": None,
                    "records_extracted": 0,
                    "status": "READY",
                },
                {
                    "source_name": "sales_json",
                    "source_type": "JSON",
                    "connection_status": "connected",
                    "last_extraction": None,
                    "records_extracted": 0,
                    "status": "READY",
                },
                {
                    "source_name": "legacy_csv",
                    "source_type": "CSV",
                    "connection_status": "connected",
                    "last_extraction": None,
                    "records_extracted": 0,
                    "status": "READY",
                },
                {
                    "source_name": "ops_database",
                    "source_type": "Database",
                    "connection_status": "connected",
                    "last_extraction": None,
                    "records_extracted": 0,
                    "status": "READY",
                },
            ]
        self.save()
