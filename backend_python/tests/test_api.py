# -*- coding: utf-8 -*-
from backend.api import ApiApp


def test_root_and_health():
    app = ApiApp()
    code, root = app.handle("GET", "/")
    assert code == 200
    assert root["application"] == "Data Engineering / ETL Pipeline"
    code, health = app.handle("GET", "/health")
    assert code == 200
    assert health["status"] in ("healthy", "degraded")


def test_pipelines_and_run():
    app = ApiApp()
    code, data = app.handle("GET", "/pipelines")
    assert code == 200
    assert len(data["pipelines"]) >= 4
    code, result = app.handle("POST", "/pipelines/customer/run", b"{}")
    assert code == 200
    assert result["result"]["status"] in ("COMPLETED", "FAILED")
