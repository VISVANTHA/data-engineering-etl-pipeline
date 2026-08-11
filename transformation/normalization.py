# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any, Dict, List


def normalize_records(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out = []
    for row in records:
        item = dict(row)
        if "email" in item and isinstance(item["email"], str):
            item["email"] = item["email"].lower()
        if "country" in item and isinstance(item["country"], str):
            item["country"] = item["country"].upper()
        if "category" in item and isinstance(item["category"], str):
            item["category"] = item["category"].lower()
        out.append(item)
    return out
