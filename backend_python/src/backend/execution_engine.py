# -*- coding: utf-8 -*-
from __future__ import annotations

import sys
import time
from typing import Any, Dict

from backend.job_manager import JobManager
from backend.scheduler import BackendScheduler
from backend.storage import RuntimeStore
from backend.version_info import repo_root

# Ensure repo root on path for shared ETL modules
ROOT = repo_root()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from orchestration.pipeline_executor import PipelineExecutor  # noqa: E402
from monitoring.pipeline_metrics import compute_metrics  # noqa: E402


class ExecutionEngine:
    def __init__(self, store: RuntimeStore, jobs: JobManager, scheduler: BackendScheduler) -> None:
        self.store = store
        self.jobs = jobs
        self.scheduler = scheduler
        self.executor = PipelineExecutor(ROOT)

    def run_pipeline(self, pipeline_id: str, force_fail: bool = False) -> Dict[str, Any]:
        self.store.ensure_pipelines()
        pipe = self.store.state["pipelines"].get(pipeline_id)
        if not pipe:
            raise KeyError("Unknown pipeline: " + pipeline_id)

        job = self.jobs.create(pipeline_id)
        self.jobs.update(job["job_id"], status="RUNNING", started=time.time())
        pipe["status"] = "RUNNING"
        self.store.save()

        definition = {
            "id": pipeline_id,
            "entity": pipe.get("entity", "customers"),
            "source": pipe.get("source", "fixtures/sample_customers.json"),
        }
        result = self.executor.execute(definition, force_fail=force_fail)

        # optional retry path for non-controlled failures already handled in executor
        if result["status"] == "FAILED" and not force_fail:
            self.jobs.update(job["job_id"], status="RETRYING", retry_count=1)
            result = self.executor.execute(definition, force_fail=False)
            result["retry_count"] = max(result.get("retry_count", 0), 1)

        completed = time.time()
        duration = round(completed - (job.get("started") or completed), 4)
        self.jobs.update(
            job["job_id"],
            status=result["status"],
            completed=completed,
            duration=duration,
            records=result.get("records_loaded", 0),
            error=result.get("error"),
            retry_count=result.get("retry_count", 0),
            quality_score=result.get("quality_score", 0),
            records_processed=result.get("records_processed", 0),
            records_loaded=result.get("records_loaded", 0),
        )

        pipe["status"] = result["status"]
        pipe["last_run"] = completed
        pipe["duration"] = result.get("duration")
        pipe["records_processed"] = result.get("records_processed", 0)
        pipe["records_loaded"] = result.get("records_loaded", 0)
        pipe["stages"] = result.get("stages", [])
        self.scheduler.schedule_next(pipeline_id)

        # side collections for dashboard
        if result.get("extraction"):
            self.store.state["extractions"].insert(
                0,
                {
                    "extraction_job": result["extraction"].get("extraction_job"),
                    "source": result["extraction"].get("source"),
                    "started": result["extraction"].get("started"),
                    "completed": result["extraction"].get("completed"),
                    "records_extracted": result["extraction"].get("records_extracted"),
                    "status": result["extraction"].get("status"),
                    "errors": result["extraction"].get("errors", []),
                    "pipeline_id": pipeline_id,
                    "job_id": job["job_id"],
                },
            )
        if result.get("transformation"):
            tr = result["transformation"]
            self.store.state["transformations"].insert(
                0,
                {
                    "transformation": tr.get("transformation"),
                    "input_records": tr.get("input_records"),
                    "output_records": tr.get("output_records"),
                    "filtered_records": tr.get("filtered_records"),
                    "enriched_records": tr.get("enriched_records"),
                    "duration": tr.get("duration"),
                    "status": tr.get("status"),
                    "stages": tr.get("stages", []),
                    "pipeline_id": pipeline_id,
                },
            )
        if result.get("quality"):
            q = dict(result["quality"])
            q["pipeline_id"] = pipeline_id
            q["job_id"] = job["job_id"]
            self.store.state["data_quality"].insert(0, q)
        for load in result.get("loads", []):
            item = dict(load)
            item["pipeline_id"] = pipeline_id
            item["job_id"] = job["job_id"]
            self.store.state["loads"].insert(0, item)

        # update source stats
        for src in self.store.state["sources"]:
            if pipe.get("entity") and pipe["entity"] in src["source_name"]:
                src["last_extraction"] = completed
                src["records_extracted"] = result.get("records_processed", 0)
                src["status"] = "OK" if result["status"] == "COMPLETED" else "ERROR"

        if result["status"] == "FAILED":
            self.store.state["failures"].insert(
                0,
                {
                    "job_id": job["job_id"],
                    "pipeline_id": pipeline_id,
                    "reason": result.get("error") or "pipeline failed",
                    "timestamp": completed,
                },
            )

        metrics = compute_metrics(self.store.state["jobs"])
        self.store.state["metrics"] = metrics
        self.store.state["monitoring"] = metrics
        self.store.save()
        return {"job": self.jobs.get(job["job_id"]), "result": result, "pipeline": pipe}
