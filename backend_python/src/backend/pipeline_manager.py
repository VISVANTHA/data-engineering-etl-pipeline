# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any, Dict, List, Optional

from backend.execution_engine import ExecutionEngine
from backend.storage import RuntimeStore


class PipelineManager:
    def __init__(self, store: RuntimeStore, engine: ExecutionEngine) -> None:
        self.store = store
        self.engine = engine
        self.store.ensure_pipelines()

    def list_pipelines(self) -> List[Dict[str, Any]]:
        self.store.ensure_pipelines()
        return list(self.store.state["pipelines"].values())

    def get(self, pipeline_id: str) -> Optional[Dict[str, Any]]:
        self.store.ensure_pipelines()
        return self.store.state["pipelines"].get(pipeline_id)

    def run(self, pipeline_id: str, force_fail: bool = False) -> Dict[str, Any]:
        return self.engine.run_pipeline(pipeline_id, force_fail=force_fail)
