# -*- coding: utf-8 -*-
from backend.api import ApiApp


def test_scheduler_next_run():
    app = ApiApp()
    app.store.ensure_pipelines()
    nxt = app.scheduler.schedule_next("customer", seconds=10)
    assert app.store.state["pipelines"]["customer"]["next_run"] == nxt
