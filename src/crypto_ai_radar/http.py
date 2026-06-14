from __future__ import annotations

import time
from typing import Any

import requests


class HttpClient:
    def __init__(self, timeout: int = 25, retries: int = 2, user_agent: str = "crypto-ai-opportunity-radar/0.1"):
        self.timeout = timeout
        self.retries = retries
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": user_agent})

    def get_json(self, url: str, params: dict[str, Any] | None = None, headers: dict[str, str] | None = None) -> Any:
        return self._request("GET", url, params=params, headers=headers)

    def post_json(
        self,
        url: str,
        payload: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> Any:
        return self._request("POST", url, json=payload or {}, headers=headers)

    def _request(self, method: str, url: str, **kwargs: Any) -> Any:
        last_error: Exception | None = None
        for attempt in range(self.retries + 1):
            try:
                response = self.session.request(method, url, timeout=self.timeout, **kwargs)
                response.raise_for_status()
                return response.json()
            except Exception as exc:  # requests exposes several transient exception types.
                last_error = exc
                if attempt >= self.retries:
                    break
                time.sleep(0.6 * (attempt + 1))
        raise RuntimeError(f"HTTP {method} failed for {url}: {last_error}") from last_error
