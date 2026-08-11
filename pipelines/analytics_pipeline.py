# -*- coding: utf-8 -*-
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from orchestration.pipeline_executor import PipelineExecutor


def run(root: Path, force_fail: bool = False) -> Dict[str, Any]:
    pipeline = {
        "id": "analytics",
        "entity": "sales",
        "source": "fixtures/sample_sales.json",
    }
    return PipelineExecutor(root).execute(pipeline, force_fail=force_fail)
