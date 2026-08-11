# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any, Dict, List, Tuple


def filter_records(
    records: List[Dict[str, Any]], entity: str
) -> Tuple[List[Dict[str, Any]], int]:
    if entity == "products":
        kept = [r for r in records if r.get("active", True)]
        return kept, len(records) - len(kept)
    return list(records), 0
