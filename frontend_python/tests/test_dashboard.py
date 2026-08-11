# -*- coding: utf-8 -*-
from pathlib import Path


def test_dashboard_assets_exist():
    web = Path(__file__).resolve().parents[1] / "src" / "frontend" / "web"
    assert (web / "index.html").exists()
    assert (web / "styles.css").exists()
    assert (web / "app.js").exists()
    html = (web / "index.html").read_text(encoding="utf-8")
    assert "Data Engineering / ETL Pipeline" in html
