# -*- coding: utf-8 -*-
from __future__ import annotations

import json
from typing import Any, Dict, Tuple
from urllib.parse import parse_qs, urlparse

from backend.job_manager import JobManager
from backend.pipeline_manager import PipelineManager
from backend.scheduler import BackendScheduler
from backend.execution_engine import ExecutionEngine
from backend.storage import RuntimeStore
from backend.version_info import (
    actual_python,
    current_branch,
    expected_backend,
    load_versions,
    validate_backend_version,
)
from monitoring.health_check import check_health
from backend.version_info import repo_root


class ApiApp:
    def __init__(self) -> None:
        self.store = RuntimeStore()
        self.jobs = JobManager(self.store)
        self.scheduler = BackendScheduler(self.store)
        self.engine = ExecutionEngine(self.store, self.jobs, self.scheduler)
        self.pipelines = PipelineManager(self.store, self.engine)
        self.store.ensure_pipelines()

    def handle(self, method: str, path: str, body: bytes = b"") -> Tuple[int, Dict[str, Any]]:
        parsed = urlparse(path)
        route = parsed.path.rstrip("/") or "/"
        query = parse_qs(parsed.query)

        if method == "GET" and route == "/":
            versions = load_versions()
            expected, actual, ok = validate_backend_version()
            return 200, {
                "application": "Data Engineering / ETL Pipeline",
                "status": "running",
                "frontend_python": versions.get("frontend_python"),
                "backend_python": actual,
                "backend_python_expected": expected,
                "branch": current_branch(),
                "version_validation": "passed" if ok else "failed",
            }

        if method == "GET" and route == "/health":
            expected, actual, ok = validate_backend_version()
            health = check_health(
                repo_root() / "storage" / "runtime",
                version_validation="passed" if ok else "failed",
            )
            health["backend_python"] = actual
            health["expected_backend_python"] = expected
            return 200, health

        if method == "GET" and route == "/pipelines":
            return 200, {"pipelines": self.pipelines.list_pipelines()}

        if method == "GET" and route.startswith("/pipelines/"):
            parts = route.split("/")
            if len(parts) == 3:
                pipe = self.pipelines.get(parts[2])
                if not pipe:
                    return 404, {"error": "pipeline not found"}
                return 200, pipe

        if method == "POST" and route.startswith("/pipelines/") and route.endswith("/run"):
            parts = route.split("/")
            pipeline_id = parts[2]
            force_fail = query.get("force_fail", ["false"])[0].lower() == "true"
            if body:
                try:
                    payload = json.loads(body.decode("utf-8") or "{}")
                    force_fail = bool(payload.get("force_fail", force_fail))
                except Exception:  # noqa: BLE001
                    pass
            try:
                result = self.pipelines.run(pipeline_id, force_fail=force_fail)
                return 200, result
            except KeyError as exc:
                return 404, {"error": str(exc)}

        if method == "GET" and route == "/jobs":
            return 200, {"jobs": self.jobs.list()}

        if method == "GET" and route.startswith("/jobs/"):
            job = self.jobs.get(route.split("/")[2])
            if not job:
                return 404, {"error": "job not found"}
            return 200, job

        if method == "GET" and route == "/sources":
            return 200, {"sources": self.store.state.get("sources", [])}

        if method == "GET" and route == "/extractions":
            return 200, {"extractions": self.store.state.get("extractions", [])}

        if method == "GET" and route == "/transformations":
            return 200, {"transformations": self.store.state.get("transformations", [])}

        if method == "GET" and route == "/data-quality":
            return 200, {"data_quality": self.store.state.get("data_quality", [])}

        if method == "GET" and route == "/loads":
            return 200, {"loads": self.store.state.get("loads", [])}

        if method == "GET" and route == "/monitoring":
            return 200, {"monitoring": self.store.state.get("monitoring", {}), "failures": self.store.state.get("failures", [])}

        if method == "GET" and route == "/metrics":
            return 200, {"metrics": self.store.state.get("metrics", {})}

        if method == "POST" and route == "/seed":
            import shutil

            fixtures = repo_root() / "fixtures"
            for entity in ("customers", "products", "sales"):
                src = fixtures / ("sample_%s.json" % entity)
                dest_dir = repo_root() / "data" / "raw" / entity
                dest_dir.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dest_dir / ("seed_%s.json" % entity))
            return 200, {"status": "seeded"}

        return 404, {"error": "not found", "path": route}
