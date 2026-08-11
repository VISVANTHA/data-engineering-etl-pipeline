# -*- coding: utf-8 -*-
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from data_quality.schema_validator import validate_schema
from data_quality.null_checker import check_nulls
from data_quality.duplicate_checker import check_duplicates
from data_quality.range_checker import check_range
from data_quality.freshness_checker import check_freshness

ENTITY_CONFIG = {
    "customers": {
        "schema": "customer_schema.json",
        "null_fields": ["customer_id", "name", "email"],
        "key": "customer_id",
        "date_field": "signup_date",
        "range_field": None,
    },
    "products": {
        "schema": "product_schema.json",
        "null_fields": ["product_id", "name", "price"],
        "key": "product_id",
        "date_field": None,
        "range_field": "price",
    },
    "sales": {
        "schema": "sales_schema.json",
        "null_fields": ["sale_id", "customer_id", "product_id", "amount"],
        "key": "sale_id",
        "date_field": "sale_date",
        "range_field": "amount",
    },
}


def build_quality_report(
    records: List[Dict[str, Any]], entity: str, schemas_dir: Path
) -> Dict[str, Any]:
    cfg = ENTITY_CONFIG.get(entity, ENTITY_CONFIG["customers"])
    checks = []
    checks.append(validate_schema(records, schemas_dir / cfg["schema"]))
    checks.append(check_nulls(records, cfg["null_fields"]))
    checks.append(check_duplicates(records, cfg["key"]))
    if cfg["range_field"]:
        checks.append(check_range(records, cfg["range_field"], min_value=0, max_value=100000))
    else:
        checks.append(
            {
                "check": "range_check",
                "status": "PASS",
                "total_records": len(records),
                "invalid_records": 0,
                "details": "not applicable",
            }
        )
    if cfg["date_field"]:
        checks.append(check_freshness(records, cfg["date_field"]))
    else:
        checks.append(
            {
                "check": "freshness_check",
                "status": "PASS",
                "total_records": len(records),
                "invalid_records": 0,
                "details": "not applicable",
            }
        )

    passed = sum(1 for c in checks if c["status"] == "PASS")
    failed = sum(1 for c in checks if c["status"] == "FAIL")
    warnings = sum(1 for c in checks if c["status"] == "WARNING")
    score = int(round(100.0 * passed / max(len(checks), 1)))
    return {
        "entity": entity,
        "overall_quality_score": score,
        "passed": passed,
        "failed": failed,
        "warnings": warnings,
        "total_records": len(records),
        "invalid_records": sum(c.get("invalid_records", 0) for c in checks),
        "checks": checks,
        "schema_validation": checks[0]["status"],
        "null_check": checks[1]["status"],
        "duplicate_check": checks[2]["status"],
        "range_check": checks[3]["status"],
        "freshness_check": checks[4]["status"],
    }
