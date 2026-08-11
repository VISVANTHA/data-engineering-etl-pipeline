# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any, Dict, List


class ExecutionMonitor:
    def __init__(self) -> None:
        self.events: List[Dict[str, Any]] = []

    def record(self, event: Dict[str, Any]) -> None:
        self.events.append(event)

    def recent(self, limit: int = 50) -> List[Dict[str, Any]]:
        return self.events[-limit:]
