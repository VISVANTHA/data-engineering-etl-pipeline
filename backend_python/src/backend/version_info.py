# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

EXPECTED_BACKEND = "3.12"
EXPECTED_FRONTEND = "3.13"
EXPECTED_BRANCH = "Python_FE3.13_BE3.12"


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def load_versions() -> dict:
    path = repo_root() / "VERSIONS.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {
        "branch": EXPECTED_BRANCH,
        "frontend_python": EXPECTED_FRONTEND,
        "backend_python": EXPECTED_BACKEND,
    }


def current_branch() -> str:
    try:
        out = subprocess.check_output(
            ["git", "branch", "--show-current"],
            cwd=str(repo_root()),
            stderr=subprocess.DEVNULL,
            universal_newlines=True,
        ).strip()
        return out or load_versions().get("branch", EXPECTED_BRANCH)
    except Exception:  # noqa: BLE001
        return load_versions().get("branch", EXPECTED_BRANCH)


def actual_python() -> str:
    return "%s.%s.%s" % sys.version_info[:3]


def expected_backend() -> str:
    return str(load_versions().get("backend_python", EXPECTED_BACKEND))


def validate_backend_version() -> tuple:
    expected = expected_backend()
    actual = actual_python()
    ok = actual.startswith(expected + ".") or actual == expected
    # also accept major.minor match only
    ok = sys.version_info[:2] == tuple(int(x) for x in expected.split(".")[:2])
    return expected, actual, ok
