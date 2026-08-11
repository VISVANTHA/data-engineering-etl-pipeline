# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List


def load_to_file(records: List[Dict[str, Any]], path: Path) -> Dict[str, Any]:
    started = time.time()
    errors = []
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
    except Exception as exc:  # noqa: BLE001
        errors.append(str(exc))
    ended = time.time()
    return {
        "destination": str(path),
        "destination_type": "File",
        "records_loaded": 0 if errors else len(records),
        "started": started,
        "completed": ended,
        "status": "FAILED" if errors else "COMPLETED",
        "errors": errors,
    }
