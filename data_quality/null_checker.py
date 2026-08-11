# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any, Dict, List


def check_nulls(records: List[Dict[str, Any]], fields: List[str]) -> Dict[str, Any]:
    invalid = 0
    for row in records:
        if any(row.get(f) in (None, "") for f in fields):
            invalid += 1
    status = "PASS" if invalid == 0 else "FAIL"
    return {
        "check": "null_check",
        "status": status,
        "total_records": len(records),
        "invalid_records": invalid,
        "details": "checked fields: " + ",".join(fields),
    }
