# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import datetime
from pathlib import Path


def partition_path(base: Path, entity: str, when: datetime = None) -> Path:
    when = when or datetime.utcnow()
    return base / entity / when.strftime("%Y") / when.strftime("%m") / when.strftime("%d")
