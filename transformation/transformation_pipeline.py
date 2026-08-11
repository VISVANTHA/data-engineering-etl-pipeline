# -*- coding: utf-8 -*-
from __future__ import annotations

import time
from typing import Any, Dict, List

from transformation.cleaning import clean_records
from transformation.validation import validate_records
from transformation.normalization import normalize_records
from transformation.filtering import filter_records
from transformation.aggregation import aggregate_sales
from transformation.enrichment import enrich_records

REQUIRED = {
    "customers": ["customer_id", "name", "email", "country", "signup_date"],
    "products": ["product_id", "name", "category", "price", "active"],
    "sales": ["sale_id", "customer_id", "product_id", "quantity", "amount", "sale_date"],
}


def run_transformation(records: List[Dict[str, Any]], entity: str) -> Dict[str, Any]:
    started = time.time()
    input_count = len(records)
    cleaned = clean_records(records)
    valid, invalid = validate_records(cleaned, REQUIRED.get(entity, []))
    normalized = normalize_records(valid)
    filtered, filtered_count = filter_records(normalized, entity)
    enriched = enrich_records(filtered, entity)
    aggregation = aggregate_sales(enriched) if entity == "sales" else {}
    ended = time.time()
    return {
        "transformation": "full_pipeline",
        "entity": entity,
        "input_records": input_count,
        "output_records": len(enriched),
        "filtered_records": filtered_count,
        "enriched_records": len(enriched),
        "invalid_records": len(invalid),
        "invalid": invalid,
        "records": enriched,
        "aggregation": aggregation,
        "duration": round(ended - started, 4),
        "status": "COMPLETED",
        "stages": [
            {"name": "Cleaning", "status": "COMPLETED", "records": len(cleaned)},
            {"name": "Validation", "status": "COMPLETED", "records": len(valid)},
            {"name": "Normalization", "status": "COMPLETED", "records": len(normalized)},
            {"name": "Filtering", "status": "COMPLETED", "records": len(filtered)},
            {"name": "Aggregation", "status": "COMPLETED", "records": len(enriched)},
            {"name": "Enrichment", "status": "COMPLETED", "records": len(enriched)},
        ],
    }
