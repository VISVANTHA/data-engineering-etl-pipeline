# -*- coding: utf-8 -*-
from __future__ import annotations

import time
from typing import Any, Dict, List

from backend.storage import RuntimeStore


class BackendScheduler:
    def __init__(self, store: RuntimeStore) -> None:
        self.store = store

    def schedule_next(self, pipeline_id: str, seconds: int = 3600) -> float:
        nxt = time.time() + seconds
        pipe = self.store.state["pipelines"].get(pipeline_id)
        if pipe:
            pipe["next_run"] = nxt
            self.store.save()
        return nxt

    def queued(self) -> List[Dict[str, Any]]:
        return [j for j in self.store.state["jobs"] if j.get("status") == "QUEUED"]
