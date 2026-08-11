# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    out = ROOT / "fixtures" / "generated_events.json"
    events = [
        {"event_id": "E001", "event_type": "ingest", "timestamp": "2024-06-01T00:00:00Z"},
        {"event_id": "E002", "event_type": "transform", "timestamp": "2024-06-01T00:01:00Z"},
    ]
    out.write_text(json.dumps(events, indent=2) + "\n", encoding="utf-8")
    print("Wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
