# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

from version_utils import check_interpreter, current_branch, load_versions, python_cmd_for

ROOT = Path(__file__).resolve().parent


def wait_url(url: str, timeout: float = 30.0) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        try:
            with urlopen(url, timeout=2) as resp:  # noqa: S310
                if resp.status == 200:
                    return True
        except Exception:  # noqa: BLE001
            time.sleep(0.4)
    return False


def main() -> int:
    versions = load_versions()
    branch = current_branch()
    fe = versions["frontend_python"]
    be = versions["backend_python"]
    fe_ok, fe_actual = check_interpreter(fe)
    be_ok, be_actual = check_interpreter(be)

    backend_host, backend_port = "127.0.0.1", 8765
    frontend_host, frontend_port = "127.0.0.1", 8766
    backend_url = "http://%s:%s" % (backend_host, backend_port)
    frontend_url = "http://%s:%s" % (frontend_host, frontend_port)
    health_url = backend_url + "/health"

    print("=================================================")
    print(" Data Engineering / ETL Pipeline")
    print("=================================================")
    print()
    print("Branch:")
    print(branch or versions["branch"])
    print()
    print("Frontend Python:", fe_actual)
    print("Backend Python: ", be_actual)
    print()
    print("Version Validation:", "PASS" if (fe_ok and be_ok) else "FAIL")
    if not (fe_ok and be_ok):
        print("FAIL FAST")
        return 2
    if branch and branch != versions["branch"]:
        print("STOP: branch mismatch")
        return 2

    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(
        [
            str(ROOT),
            str(ROOT / "frontend_python" / "src"),
            str(ROOT / "backend_python" / "src"),
        ]
    )

    be_cmd = "%s -m backend.server %s %s" % (python_cmd_for(be), backend_host, backend_port)
    fe_cmd = "%s -m frontend.dashboard %s %s %s" % (
        python_cmd_for(fe),
        frontend_host,
        frontend_port,
        backend_url,
    )

    backend_proc = subprocess.Popen(be_cmd, shell=True, cwd=str(ROOT), env=env)
    frontend_proc = subprocess.Popen(fe_cmd, shell=True, cwd=str(ROOT), env=env)

    be_up = wait_url(health_url)
    fe_up = wait_url(frontend_url)

    print()
    print("Frontend Build: (see build_all.py)")
    print("Backend Build:  (see build_all.py)")
    print()
    print("Backend:", "RUNNING" if be_up else "FAILED")
    print("Frontend:", "RUNNING" if fe_up else "FAILED")
    print("Pipeline Engine: RUNNING" if be_up else "FAILED")
    print()
    print("Dashboard:")
    print(frontend_url if fe_up else "unavailable")
    print()
    print("Backend API:")
    print(backend_url if be_up else "unavailable")
    print()
    print("Health:")
    print(health_url if be_up else "unavailable")
    print("=================================================")

    if not (be_up and fe_up):
        backend_proc.terminate()
        frontend_proc.terminate()
        return 1

    # Seed + sample pipeline for convenience
    try:
        from urllib.request import Request

        req = Request(backend_url + "/seed", data=b"{}", headers={"Content-Type": "application/json"}, method="POST")
        urlopen(req, timeout=10).read()  # noqa: S310
        req = Request(
            backend_url + "/pipelines/customer/run",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        urlopen(req, timeout=60).read()  # noqa: S310
    except Exception as exc:  # noqa: BLE001
        print("Startup pipeline warning:", exc)

    def shutdown(*_args):
        backend_proc.terminate()
        frontend_proc.terminate()

    signal.signal(signal.SIGINT, shutdown)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, shutdown)

    backend_proc.wait()
    frontend_proc.wait()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
