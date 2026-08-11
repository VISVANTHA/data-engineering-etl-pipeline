# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any, Dict


class RetryManager:
    def __init__(self, max_retries: int = 2) -> None:
        self.max_retries = max_retries

    def should_retry(self, job: Dict[str, Any]) -> bool:
        return int(job.get("retry_count", 0) or 0) < self.max_retries

    def mark_retry(self, job: Dict[str, Any]) -> Dict[str, Any]:
        job = dict(job)
        job["retry_count"] = int(job.get("retry_count", 0) or 0) + 1
        job["status"] = "RETRYING"
        return job
