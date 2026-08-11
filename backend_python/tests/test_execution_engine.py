# -*- coding: utf-8 -*-
from backend.api import ApiApp


def test_execution_success_and_failure():
    app = ApiApp()
    ok = app.engine.run_pipeline("product", force_fail=False)
    assert ok["result"]["status"] == "COMPLETED"
    bad = app.engine.run_pipeline("product", force_fail=True)
    assert bad["result"]["status"] == "FAILED"
    assert bad["job"]["status"] == "FAILED"
