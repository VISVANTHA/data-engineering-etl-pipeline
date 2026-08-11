# -*- coding: utf-8 -*-
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> int:
    print("Running shared quality fixture for coverage-py-beniget")
    print("Root:", ROOT)
    targets = list(ROOT.glob("*"))
    print("Files:", len(targets))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
