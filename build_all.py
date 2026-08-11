# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from version_utils import check_interpreter, current_branch, load_versions, python_cmd_for

ROOT = Path(__file__).resolve().parent


def run(cmd: str, cwd: Path = None) -> None:
    print(">>", cmd)
    subprocess.check_call(cmd, shell=True, cwd=str(cwd or ROOT))


def main() -> int:
    versions = load_versions()
    branch = current_branch()
    expected_branch = versions["branch"]
    fe = versions["frontend_python"]
    be = versions["backend_python"]

    print("=================================================")
    print(" Data Engineering / ETL Pipeline — build_all")
    print("=================================================")
    print("Branch:", branch)
    if branch and branch != expected_branch:
        print("STOP: current branch %s != expected %s" % (branch, expected_branch))
        return 2

    fe_ok, fe_actual = check_interpreter(fe)
    be_ok, be_actual = check_interpreter(be)
    print("Expected Frontend: Python", fe)
    print("Actual Frontend:  ", fe_actual)
    print("Expected Backend:  Python", be)
    print("Actual Backend:   ", be_actual)
    print("Version Validation:", "PASS" if (fe_ok and be_ok) else "FAIL")
    if not (fe_ok and be_ok):
        print("FAIL FAST")
        return 2

    fe_py = python_cmd_for(fe)
    be_py = python_cmd_for(be)

    # Install build tooling in isolation via each interpreter
    run("%s -m pip install -U pip build wheel pytest setuptools" % fe_py)
    run("%s -m pip install -U pip build wheel pytest setuptools" % be_py)

    # Clean previous dist artifacts but keep directory
    for dist in (ROOT / "frontend_python" / "dist", ROOT / "backend_python" / "dist"):
        for item in dist.glob("*"):
            if item.name == ".gitkeep":
                continue
            if item.is_file():
                item.unlink()
            else:
                shutil.rmtree(item)

    run("%s -m build" % fe_py, cwd=ROOT / "frontend_python")
    run("%s -m build" % be_py, cwd=ROOT / "backend_python")

    fe_artifacts = list((ROOT / "frontend_python" / "dist").glob("*.whl")) + list(
        (ROOT / "frontend_python" / "dist").glob("*.tar.gz")
    )
    be_artifacts = list((ROOT / "backend_python" / "dist").glob("*.whl")) + list(
        (ROOT / "backend_python" / "dist").glob("*.tar.gz")
    )
    if not fe_artifacts or not be_artifacts:
        print("Build artifacts missing")
        return 1

    # Install editable for tests
    run("%s -m pip install -e ." % fe_py, ROOT / "frontend_python")
    run("%s -m pip install -e ." % be_py, ROOT / "backend_python")

    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT) + os.pathsep + str(ROOT / "frontend_python" / "src") + os.pathsep + str(
        ROOT / "backend_python" / "src"
    )

    print("Running frontend tests...")
    subprocess.check_call(
        "%s -m pytest -q" % fe_py,
        shell=True,
        cwd=str(ROOT / "frontend_python"),
        env=env,
    )
    print("Running backend tests...")
    subprocess.check_call(
        "%s -m pytest -q" % be_py,
        shell=True,
        cwd=str(ROOT / "backend_python"),
        env=env,
    )

    print("Running ETL validation...")
    subprocess.check_call("%s scripts/validate_data.py" % be_py, shell=True, cwd=str(ROOT), env=env)
    subprocess.check_call("%s scripts/seed_data.py" % be_py, shell=True, cwd=str(ROOT), env=env)
    subprocess.check_call("%s scripts/run_pipeline.py customer" % be_py, shell=True, cwd=str(ROOT), env=env)

    print("E2E fixture pipeline: PASS")
    print("Frontend Build: PASS")
    print("Backend Build: PASS")
    print("Tests: PASS")
    (ROOT / "storage" / "runtime").mkdir(parents=True, exist_ok=True)
    (ROOT / "storage" / "runtime" / "last_build.json").write_text(
        json.dumps(
            {
                "branch": expected_branch,
                "frontend": fe_actual,
                "backend": be_actual,
                "fe_build": "PASS",
                "be_build": "PASS",
                "tests": "PASS",
                "etl": "PASS",
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
