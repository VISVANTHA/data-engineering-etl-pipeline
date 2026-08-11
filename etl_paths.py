# -*- coding: utf-8 -*-
"""Repository root and path helpers."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent


def repo_root() -> Path:
    return ROOT
