# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any, Dict, List


def compute_metrics(jobs: List[Dict[str, Any]]) -> Dict[str, Any]:
    completed = [j for j in jobs if j.get("status") == "COMPLETED"]
    failed = [j for j in jobs if j.get("status") == "FAILED"]
    records_processed = sum(int(j.get("records_processed", 0) or 0) for j in jobs)
    records_loaded = sum(int(j.get("records_loaded", 0) or 0) for j in jobs)
    durations = [float(j.get("duration", 0) or 0) for j in completed]
    retries = sum(int(j.get("retry_count", 0) or 0) for j in jobs)
    quality_scores = [float(j.get("quality_score", 0) or 0) for j in completed if "quality_score" in j]
    return {
        "pipeline_throughput": len(completed),
        "records_processed": records_processed,
        "records_loaded": records_loaded,
        "execution_duration": round(sum(durations), 4),
        "failure_count": len(failed),
        "retry_count": retries,
        "data_quality_score": round(sum(quality_scores) / len(quality_scores), 2) if quality_scores else 0,
    }
