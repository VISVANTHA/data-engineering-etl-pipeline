# -*- coding: utf-8 -*-
from __future__ import annotations

import json
from typing import Any, Dict, Optional
from urllib.error import URLError, HTTPError
from urllib.request import Request, urlopen


class ApiClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8765") -> None:
        self.base_url = base_url.rstrip("/")

    def _request(self, method: str, path: str, payload: Optional[dict] = None) -> Dict[str, Any]:
        url = self.base_url + path
        data = None
        headers = {"Accept": "application/json"}
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        req = Request(url, data=data, headers=headers, method=method)
        try:
            with urlopen(req, timeout=30) as resp:  # noqa: S310
                body = resp.read().decode("utf-8")
                return json.loads(body) if body else {}
        except HTTPError as exc:
            body = exc.read().decode("utf-8")
            try:
                return json.loads(body)
            except Exception:  # noqa: BLE001
                return {"error": body or str(exc), "status_code": exc.code}
        except URLError as exc:
            return {"error": str(exc.reason), "connected": False}

    def root(self) -> Dict[str, Any]:
        return self._request("GET", "/")

    def health(self) -> Dict[str, Any]:
        return self._request("GET", "/health")

    def pipelines(self) -> Dict[str, Any]:
        return self._request("GET", "/pipelines")

    def run_pipeline(self, pipeline_id: str, force_fail: bool = False) -> Dict[str, Any]:
        return self._request("POST", "/pipelines/%s/run" % pipeline_id, {"force_fail": force_fail})

    def jobs(self) -> Dict[str, Any]:
        return self._request("GET", "/jobs")

    def sources(self) -> Dict[str, Any]:
        return self._request("GET", "/sources")

    def extractions(self) -> Dict[str, Any]:
        return self._request("GET", "/extractions")

    def transformations(self) -> Dict[str, Any]:
        return self._request("GET", "/transformations")

    def data_quality(self) -> Dict[str, Any]:
        return self._request("GET", "/data-quality")

    def loads(self) -> Dict[str, Any]:
        return self._request("GET", "/loads")

    def monitoring(self) -> Dict[str, Any]:
        return self._request("GET", "/monitoring")

    def metrics(self) -> Dict[str, Any]:
        return self._request("GET", "/metrics")
