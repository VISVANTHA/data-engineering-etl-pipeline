# -*- coding: utf-8 -*-
"""Validate all 20 FE/BE branches: version pins, builds, tests, ETL."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAIRS = [
    ("3.9", "3.10"), ("3.9", "3.11"), ("3.9", "3.12"), ("3.9", "3.13"),
    ("3.10", "3.9"), ("3.10", "3.11"), ("3.10", "3.12"), ("3.10", "3.13"),
    ("3.11", "3.9"), ("3.11", "3.10"), ("3.11", "3.12"), ("3.11", "3.13"),
    ("3.12", "3.9"), ("3.12", "3.10"), ("3.12", "3.11"), ("3.12", "3.13"),
    ("3.13", "3.9"), ("3.13", "3.10"), ("3.13", "3.11"), ("3.13", "3.12"),
]


def log(msg: str) -> None:
    print(msg, flush=True)


def run(cmd, cwd=None, env=None):
    return subprocess.run(
        cmd,
        shell=True,
        cwd=str(cwd or ROOT),
        env=env,
        universal_newlines=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )


def check_requires(path: Path, version: str) -> bool:
    text = path.read_text(encoding="utf-8")
    m = re.search(r'requires-python\s*=\s*"([^"]+)"', text)
    if not m:
        return False
    return (">=%s," % version) in m.group(1) or m.group(1).startswith(version)


def validate_branch(fe: str, be: str) -> dict:
    branch = "Python_FE%s_BE%s" % (fe, be)
    row = {
        "branch": branch,
        "fe": fe,
        "be": be,
        "fe_build": "FAIL",
        "be_build": "FAIL",
        "tests": "FAIL",
        "etl_e2e": "FAIL",
        "url": "",
        "status": "FAIL",
        "detail": "",
    }
    subprocess.check_call(["git", "checkout", branch], cwd=str(ROOT), stdout=subprocess.DEVNULL)
    versions = json.loads((ROOT / "VERSIONS.json").read_text(encoding="utf-8"))
    if versions.get("frontend_python") != fe or versions.get("backend_python") != be:
        row["detail"] = "VERSIONS.json mismatch"
        return row
    if not check_requires(ROOT / "frontend_python" / "pyproject.toml", fe):
        row["detail"] = "frontend requires-python mismatch"
        return row
    if not check_requires(ROOT / "backend_python" / "pyproject.toml", be):
        row["detail"] = "backend requires-python mismatch"
        return row

    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(
        [str(ROOT), str(ROOT / "frontend_python" / "src"), str(ROOT / "backend_python" / "src")]
    )

    for dist in (ROOT / "frontend_python" / "dist", ROOT / "backend_python" / "dist"):
        for item in list(dist.glob("*")):
            if item.name != ".gitkeep" and item.is_file():
                item.unlink()

    # --no-isolation keeps validation tractable across 20 branches
    fe_build = run("py -%s -m build --no-isolation" % fe, cwd=ROOT / "frontend_python", env=env)
    be_build = run("py -%s -m build --no-isolation" % be, cwd=ROOT / "backend_python", env=env)
    fe_ok = fe_build.returncode == 0 and any((ROOT / "frontend_python" / "dist").glob("*.whl"))
    be_ok = be_build.returncode == 0 and any((ROOT / "backend_python" / "dist").glob("*.whl"))
    row["fe_build"] = "PASS" if fe_ok else "FAIL"
    row["be_build"] = "PASS" if be_ok else "FAIL"
    if not (fe_ok and be_ok):
        row["detail"] = "build failed fe=%s be=%s" % (fe_build.returncode, be_build.returncode)
        if fe_build.returncode != 0:
            row["detail"] += " | fe: " + (fe_build.stdout or "")[-300:]
        if be_build.returncode != 0:
            row["detail"] += " | be: " + (be_build.stdout or "")[-300:]
        return row

    fe_tests = run("py -%s -m pytest -q" % fe, cwd=ROOT / "frontend_python", env=env)
    be_tests = run("py -%s -m pytest -q" % be, cwd=ROOT / "backend_python", env=env)
    tests_ok = fe_tests.returncode == 0 and be_tests.returncode == 0
    row["tests"] = "PASS" if tests_ok else "FAIL"
    if not tests_ok:
        row["detail"] = "tests failed"
        return row

    etl = run("py -%s scripts/run_pipeline.py customer" % be, cwd=ROOT, env=env)
    row["etl_e2e"] = "PASS" if etl.returncode == 0 else "FAIL"
    if etl.returncode != 0:
        row["detail"] = "etl failed: " + (etl.stdout or "")[-200:]
        return row

    row["status"] = "PASS"
    row["detail"] = "ok"
    return row


def main() -> int:
    rows = []
    for fe, be in PAIRS:
        log("Validating Python_FE%s_BE%s ..." % (fe, be))
        row = validate_branch(fe, be)
        log(" -> %s fe_build=%s be_build=%s tests=%s etl=%s (%s)" % (
            row["status"], row["fe_build"], row["be_build"], row["tests"], row["etl_e2e"], row["detail"]
        ))
        rows.append(row)

    subprocess.check_call(["git", "checkout", "Python_FE3.9_BE3.10"], cwd=str(ROOT))
    # Current branch live URL recorded after server start by caller
    for row in rows:
        if row["branch"] == "Python_FE3.9_BE3.10" and row["status"] == "PASS":
            row["url"] = "http://127.0.0.1:8766"

    out = ROOT / "storage" / "runtime" / "validation_matrix.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")

    md = [
        "| # | Branch | FE | BE | FE Build | BE Build | Tests | ETL E2E | URL | Status |",
        "| -- | -------------------- | ---- | ---- | -------- | -------- | ----- | ------- | --- | ------ |",
    ]
    for i, row in enumerate(rows, 1):
        md.append(
            "| %d | %s | %s | %s | %s | %s | %s | %s | %s | %s |"
            % (
                i,
                row["branch"],
                row["fe"],
                row["be"],
                row["fe_build"],
                row["be_build"],
                row["tests"],
                row["etl_e2e"],
                row["url"] or "-",
                row["status"],
            )
        )
    (ROOT / "storage" / "runtime" / "validation_matrix.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    log("Wrote " + str(out))
    failed = [r for r in rows if r["status"] != "PASS"]
    log("PASS=%d FAIL=%d" % (len(rows) - len(failed), len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
