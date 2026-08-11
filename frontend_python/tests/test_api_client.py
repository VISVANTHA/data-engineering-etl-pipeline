# -*- coding: utf-8 -*-
from frontend.api_client import ApiClient


def test_api_client_handles_disconnect():
    client = ApiClient("http://127.0.0.1:59999")
    result = client.health()
    assert "error" in result or result.get("connected") is False
