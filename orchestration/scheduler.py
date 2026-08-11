# -*- coding: utf-8 -*-
from __future__ import annotations

import time
from typing import Any, Dict, List


class Scheduler:
    def __init__(self) -> None:
        self.queue: List[Dict[str, Any]] = []

    def schedule(self, pipeline_id: str, when: float = None) -> Dict[str, Any]:
        item = {
            "pipeline_id": pipeline_id,
            "scheduled_at": when or time.time(),
            "status": "QUEUED",
        }
        self.queue.append(item)
        return item

    def next_jobs(self) -> List[Dict[str, Any]]:
        ready = [j for j in self.queue if j["status"] == "QUEUED"]
        return ready
