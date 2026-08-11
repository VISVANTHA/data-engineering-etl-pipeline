# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any, Dict, List


def check_duplicates(records: List[Dict[str, Any]], key: str) -> Dict[str, Any]:
    seen = set()
    invalid = 0
    for row in records:
        value = row.get(key)
        if value in seen:
            invalid += 1
        else:
            seen.add(value)
    status = "PASS" if invalid == 0 else "FAIL"
    return {
        "check": "duplicate_check",
        "status": status,
        "total_records": len(records),
        "invalid_records": invalid,
        "details": "unique key: " + key,
    }
