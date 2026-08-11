# -*- coding: utf-8 -*-
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


def validate_schema(records: List[Dict[str, Any]], schema_path: Path) -> Dict[str, Any]:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    required = schema.get("required", [])
    invalid = 0
    for row in records:
        if any(field not in row for field in required):
            invalid += 1
    status = "PASS" if invalid == 0 else "FAIL"
    return {
        "check": "schema_validation",
        "status": status,
        "total_records": len(records),
        "invalid_records": invalid,
        "details": "required fields: " + ",".join(required),
    }
