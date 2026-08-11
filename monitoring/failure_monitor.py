# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any, Dict, List


class FailureMonitor:
    def __init__(self) -> None:
        self.failures: List[Dict[str, Any]] = []

    def record_failure(self, job_id: str, reason: str, details: Dict[str, Any] = None) -> None:
        self.failures.append(
            {
                "job_id": job_id,
                "reason": reason,
                "details": details or {},
            }
        )

    def all(self) -> List[Dict[str, Any]]:
        return list(self.failures)
