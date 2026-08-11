# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, List


def check_freshness(
    records: List[Dict[str, Any]], date_field: str, max_age_days: int = 3650
) -> Dict[str, Any]:
    cutoff = datetime.utcnow() - timedelta(days=max_age_days)
    invalid = 0
    for row in records:
        raw = row.get(date_field)
        if not raw:
            invalid += 1
            continue
        try:
            dt = datetime.strptime(str(raw)[:10], "%Y-%m-%d")
            if dt < cutoff:
                invalid += 1
        except ValueError:
            invalid += 1
    status = "PASS" if invalid == 0 else "WARNING" if invalid else "PASS"
    if invalid:
        status = "WARNING"
    else:
        status = "PASS"
    return {
        "check": "freshness_check",
        "status": status,
        "total_records": len(records),
        "invalid_records": invalid,
        "details": "date_field=%s max_age_days=%s" % (date_field, max_age_days),
    }
