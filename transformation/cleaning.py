# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any, Dict, List


def clean_records(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    cleaned = []
    for row in records:
        item = {}
        for key, value in row.items():
            if isinstance(value, str):
                item[key] = value.strip()
            else:
                item[key] = value
        cleaned.append(item)
    return cleaned
