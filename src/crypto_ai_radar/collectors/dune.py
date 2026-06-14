from __future__ import annotations

from typing import Any

from crypto_ai_radar.http import HttpClient


class DuneClient:
    def __init__(self, api_key: str, http: HttpClient | None = None):
        self.api_key = api_key
        self.http = http or HttpClient()

    def latest_results(self, query_id: int) -> dict[str, Any]:
        headers = {"x-dune-api-key": self.api_key}
        return self.http.get_json(f"https://api.dune.com/api/v1/query/{query_id}/results", headers=headers)


def collect_latest_results(config: dict[str, Any], api_key: str) -> list[dict[str, Any]]:
    client = DuneClient(api_key)
    signals = []
    for query in config.get("latest_result_queries", []):
        query_id = query.get("query_id")
        if not query_id:
            continue
        payload = client.latest_results(int(query_id))
        rows = ((payload.get("result") or {}).get("rows") or [])[:20]
        signals.append(
            {
                "name": query.get("name") or f"dune_query_{query_id}",
                "query_id": query_id,
                "row_count": len(rows),
                "rows": rows,
            }
        )
    return signals
