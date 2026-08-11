# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Any, Dict, List


def aggregate_sales(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    total_amount = 0.0
    total_qty = 0
    for row in records:
        total_amount += float(row.get("amount", 0) or 0)
        total_qty += int(row.get("quantity", 0) or 0)
    return {
        "total_amount": round(total_amount, 2),
        "total_quantity": total_qty,
        "sale_count": len(records),
    }
