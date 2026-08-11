# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any, Dict, List, Optional


def check_range(
    records: List[Dict[str, Any]],
    field: str,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
) -> Dict[str, Any]:
    invalid = 0
    for row in records:
        if field not in row:
            continue
        try:
            value = float(row[field])
        except (TypeError, ValueError):
            invalid += 1
            continue
        if min_value is not None and value < min_value:
            invalid += 1
        elif max_value is not None and value > max_value:
            invalid += 1
    status = "PASS" if invalid == 0 else "FAIL"
    return {
        "check": "range_check",
        "status": status,
        "total_records": len(records),
        "invalid_records": invalid,
        "details": "field=%s min=%s max=%s" % (field, min_value, max_value),
    }
