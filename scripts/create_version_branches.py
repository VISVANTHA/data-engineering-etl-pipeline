# -*- coding: utf-8 -*-
"""Create the remaining 19 FE/BE version branches from the base branch."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PAIRS = [
    ("3.9", "3.10"),
    ("3.9", "3.11"),
    ("3.9", "3.12"),
    ("3.9", "3.13"),
    ("3.10", "3.9"),
    ("3.10", "3.11"),
    ("3.10", "3.12"),
    ("3.10", "3.13"),
    ("3.11", "3.9"),
    ("3.11", "3.10"),
    ("3.11", "3.12"),
    ("3.11", "3.13"),
    ("3.12", "3.9"),
    ("3.12", "3.10"),
    ("3.12", "3.11"),
    ("3.12", "3.13"),
    ("3.13", "3.9"),
    ("3.13", "3.10"),
    ("3.13", "3.11"),
    ("3.13", "3.12"),
]


def run(cmd):
    print(">>", " ".join(cmd))
    subprocess.check_call(cmd, cwd=str(ROOT))


def existing_branches():
    out = subprocess.check_output(["git", "branch"], cwd=str(ROOT), universal_newlines=True)
    names = set()
    for line in out.splitlines():
        names.add(line.replace("*", "").strip())
    return names


def set_requires(path: Path, version: str) -> None:
    text = path.read_text(encoding="utf-8")
    major, minor = version.split(".")
    upper = "%s.%s" % (major, int(minor) + 1)
    text = re.sub(
        r'requires-python\s*=\s*"[^"]+"',
        'requires-python = ">=%s,<%s"' % (version, upper),
        text,
        count=1,
    )
    path.write_text(text, encoding="utf-8")


def patch_branch(fe: str, be: str) -> None:
    branch = "Python_FE%s_BE%s" % (fe, be)
    versions = {
        "branch": branch,
        "frontend_python": fe,
        "backend_python": be,
        "application": "Data Engineering / ETL Pipeline",
    }
    (ROOT / "VERSIONS.json").write_text(json.dumps(versions, indent=2) + "\n", encoding="utf-8")
    set_requires(ROOT / "frontend_python" / "pyproject.toml", fe)
    set_requires(ROOT / "backend_python" / "pyproject.toml", be)

    for rel in [
        "backend_python/src/backend/version_info.py",
        "frontend_python/src/frontend/version_info.py",
    ]:
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        text = re.sub(r'EXPECTED_BACKEND = "[^"]+"', 'EXPECTED_BACKEND = "%s"' % be, text)
        text = re.sub(r'EXPECTED_FRONTEND = "[^"]+"', 'EXPECTED_FRONTEND = "%s"' % fe, text)
        text = re.sub(r'EXPECTED_BRANCH = "[^"]+"', 'EXPECTED_BRANCH = "%s"' % branch, text)
        path.write_text(text, encoding="utf-8")

    app = ROOT / "configs" / "application.yaml"
    text = app.read_text(encoding="utf-8")
    text = re.sub(r"branch: .*", "branch: %s" % branch, text)
    text = re.sub(r'frontend_python: ".*"', 'frontend_python: "%s"' % fe, text)
    text = re.sub(r'backend_python: ".*"', 'backend_python: "%s"' % be, text)
    app.write_text(text, encoding="utf-8")

    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    text = re.sub(r"Branch: `Python_FE[^`]+`", "Branch: `%s`" % branch, text)
    text = re.sub(r"Frontend Python: \*\*[0-9.]+\*\*", "Frontend Python: **%s**" % fe, text)
    text = re.sub(r"Backend Python: \*\*[0-9.]+\*\*", "Backend Python: **%s**" % be, text)
    text = re.sub(
        r"cd frontend_python && py -[0-9.]+ -m build",
        "cd frontend_python && py -%s -m build" % fe,
        text,
    )
    text = re.sub(
        r"cd backend_python && py -[0-9.]+ -m build",
        "cd backend_python && py -%s -m build" % be,
        text,
    )
    readme.write_text(text, encoding="utf-8")

    arch = ROOT / "ARCHITECTURE.txt"
    text = arch.read_text(encoding="utf-8")
    text = re.sub(r"Current documentation baseline: .*", "Current documentation baseline: %s" % branch, text)
    text = re.sub(
        r"\(Frontend Python .*?, Backend Python .*?\)\.",
        "(Frontend Python %s, Backend Python %s)." % (fe, be),
        text,
    )
    arch.write_text(text, encoding="utf-8")

    compose = ROOT / "docker-compose.yml"
    text = compose.read_text(encoding="utf-8")
    text = re.sub(r"image: python:[0-9.]+-slim", "image: python:%s-slim" % be, text, count=1)
    text = re.sub(r"image: python:[0-9.]+-slim", "image: python:%s-slim" % fe, text, count=1)
    compose.write_text(text, encoding="utf-8")


def main() -> int:
    existing = existing_branches()
    for fe, be in PAIRS:
        branch = "Python_FE%s_BE%s" % (fe, be)
        if branch == "Python_FE3.9_BE3.10":
            continue
        if branch in existing:
            print("exists", branch)
            continue
        run(["git", "checkout", "-b", branch])
        patch_branch(fe, be)
        run(["git", "add", "-A"])
        msg = "Configure %s (FE %s / BE %s)" % (branch, fe, be)
        subprocess.check_call(["git", "commit", "-m", msg], cwd=str(ROOT))
        existing.add(branch)
    run(["git", "checkout", "Python_FE3.9_BE3.10"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
