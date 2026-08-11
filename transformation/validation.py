# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any, Dict, List, Tuple


def validate_records(
    records: List[Dict[str, Any]], required_fields: List[str]
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    valid = []
    invalid = []
    for row in records:
        missing = [f for f in required_fields if f not in row or row[f] in (None, "")]
        if missing:
            bad = dict(row)
            bad["_errors"] = ["missing:" + ",".join(missing)]
            invalid.append(bad)
        else:
            valid.append(row)
    return valid, invalid
