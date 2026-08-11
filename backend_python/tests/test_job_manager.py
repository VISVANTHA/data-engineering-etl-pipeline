# -*- coding: utf-8 -*-
from backend.api import ApiApp


def test_job_create_and_list():
    app = ApiApp()
    job = app.jobs.create("customer")
    assert job["status"] == "QUEUED"
    assert any(j["job_id"] == job["job_id"] for j in app.jobs.list())
