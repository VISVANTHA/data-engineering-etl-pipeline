# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from data_quality.quality_report import build_quality_report  # noqa: E402


def main() -> int:
    ok = True
    for entity, sample in (
        ("customers", "sample_customers.json"),
        ("products", "sample_products.json"),
        ("sales", "sample_sales.json"),
    ):
        records = json.loads((ROOT / "fixtures" / sample).read_text(encoding="utf-8"))
        report = build_quality_report(records, entity, ROOT / "schemas")
        print(entity, report["overall_quality_score"], report["failed"])
        if report["failed"] > 0:
            ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
