# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Dict, List


class DependencyManager:
    def __init__(self, definitions: List[Dict]) -> None:
        self.definitions = {d["id"]: d for d in definitions}

    def dependencies_for(self, pipeline_id: str) -> List[str]:
        return list(self.definitions.get(pipeline_id, {}).get("depends_on", []))

    def ready(self, pipeline_id: str, completed: List[str]) -> bool:
        deps = self.dependencies_for(pipeline_id)
        return all(d in completed for d in deps)
