# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any, Dict, List


def enrich_records(records: List[Dict[str, Any]], entity: str) -> List[Dict[str, Any]]:
    out = []
    for row in records:
        item = dict(row)
        item["_entity"] = entity
        item["_enriched"] = True
        out.append(item)
    return out
