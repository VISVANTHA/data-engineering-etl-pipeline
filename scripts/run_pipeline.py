# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from orchestration.pipeline_executor import PipelineExecutor  # noqa: E402


def main(argv=None) -> int:
    argv = argv or sys.argv[1:]
    pipeline_id = argv[0] if argv else "customer"
    definitions = json.loads((ROOT / "pipelines" / "pipeline_definitions.json").read_text(encoding="utf-8"))
    pipeline = next(p for p in definitions["pipelines"] if p["id"] == pipeline_id)
    result = PipelineExecutor(ROOT).execute(pipeline)
    print(json.dumps({"status": result["status"], "records_loaded": result["records_loaded"]}, indent=2))
    return 0 if result["status"] == "COMPLETED" else 1


if __name__ == "__main__":
    sys.exit(main())
