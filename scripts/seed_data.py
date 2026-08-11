# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    fixtures = ROOT / "fixtures"
    for entity in ("customers", "products", "sales"):
        src = fixtures / ("sample_%s.json" % entity)
        dest_dir = ROOT / "data" / "raw" / entity
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / ("seed_%s.json" % entity)
        shutil.copyfile(src, dest)
        print("Seeded", dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
