# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, Tuple

ROOT = Path(__file__).resolve().parent


def load_versions() -> Dict[str, str]:
    return json.loads((ROOT / "VERSIONS.json").read_text(encoding="utf-8"))


def current_branch() -> str:
    try:
        return subprocess.check_output(
            ["git", "branch", "--show-current"],
            cwd=str(ROOT),
            universal_newlines=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except Exception:  # noqa: BLE001
        return load_versions().get("branch", "")


def python_cmd_for(version: str) -> str:
    return "py -%s" % version


def major_minor(version_str: str) -> Tuple[int, int]:
    parts = version_str.split(".")
    return int(parts[0]), int(parts[1])


def check_interpreter(version: str) -> Tuple[bool, str]:
    code = "import sys; print('%s.%s.%s' % sys.version_info[:3])"
    cmd = [sys.executable]
    # Prefer the requested version via py launcher when available
    try:
        out = subprocess.check_output(
            ["py", "-%s" % version, "-c", code],
            universal_newlines=True,
            stderr=subprocess.STDOUT,
        ).strip()
        ok = major_minor(out) == major_minor(version)
        return ok, out
    except Exception as exc:  # noqa: BLE001
        return False, str(exc)
