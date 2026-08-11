# -*- coding: utf-8 -*-
from __future__ import annotations

import time
import uuid
from typing import Any, Dict, List, Optional

from backend.storage import RuntimeStore


class JobManager:
    def __init__(self, store: RuntimeStore) -> None:
        self.store = store

    def create(self, pipeline_id: str) -> Dict[str, Any]:
        job = {
            "job_id": "job-" + uuid.uuid4().hex[:10],
            "pipeline": pipeline_id,
            "status": "QUEUED",
            "started": None,
            "completed": None,
            "duration": None,
            "records": 0,
            "worker": "executor-1",
            "error": None,
            "retry_count": 0,
        }
        self.store.state["jobs"].insert(0, job)
        self.store.save()
        return job

    def update(self, job_id: str, **fields: Any) -> Optional[Dict[str, Any]]:
        for job in self.store.state["jobs"]:
            if job["job_id"] == job_id:
                job.update(fields)
                self.store.save()
                return job
        return None

    def get(self, job_id: str) -> Optional[Dict[str, Any]]:
        for job in self.store.state["jobs"]:
            if job["job_id"] == job_id:
                return job
        return None

    def list(self) -> List[Dict[str, Any]]:
        return list(self.store.state["jobs"])
