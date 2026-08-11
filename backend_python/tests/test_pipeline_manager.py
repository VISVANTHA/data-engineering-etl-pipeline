# -*- coding: utf-8 -*-
from backend.api import ApiApp


def test_pipeline_manager_list():
    app = ApiApp()
    pipes = app.pipelines.list_pipelines()
    ids = {p["pipeline_id"] for p in pipes}
    assert {"customer", "product", "sales", "analytics"} <= ids
