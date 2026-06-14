from __future__ import annotations

from typing import Any

from crypto_ai_radar.http import HttpClient
from crypto_ai_radar.utils import pct_change, safe_float


class HyperliquidClient:
    def __init__(self, http: HttpClient | None = None):
        self.http = http or HttpClient()

    def perp_contexts(self) -> list[dict[str, Any]]:
        payload = self.http.post_json("https://api.hyperliquid.xyz/info", {"type": "metaAndAssetCtxs"})
        if not isinstance(payload, list) or len(payload) != 2:
            raise RuntimeError("Unexpected Hyperliquid metaAndAssetCtxs response")
        meta, contexts = payload
        universe = meta.get("universe", [])
        rows = []
        for asset, ctx in zip(universe, contexts):
            if asset.get("isDelisted"):
                continue
            mark_price = safe_float(ctx.get("markPx"))
            open_interest_base = safe_float(ctx.get("openInterest"))
            prev_day_price = safe_float(ctx.get("prevDayPx"))
            rows.append(
                {
                    "symbol": asset.get("name"),
                    "max_leverage": asset.get("maxLeverage"),
                    "funding_rate_hourly": safe_float(ctx.get("funding")),
                    "premium": safe_float(ctx.get("premium")),
                    "mark_price": mark_price,
                    "mid_price": safe_float(ctx.get("midPx")),
                    "oracle_price": safe_float(ctx.get("oraclePx")),
                    "open_interest_base": open_interest_base,
                    "open_interest_usd": open_interest_base * mark_price,
                    "day_volume_usd": safe_float(ctx.get("dayNtlVlm")),
                    "day_base_volume": safe_float(ctx.get("dayBaseVlm")),
                    "price_change_24h_pct": pct_change(mark_price, prev_day_price) if prev_day_price else None,
                }
            )
        return rows

    def predicted_fundings(self) -> dict[str, list[dict[str, Any]]]:
        payload = self.http.post_json("https://api.hyperliquid.xyz/info", {"type": "predictedFundings"})
        results: dict[str, list[dict[str, Any]]] = {}
        for item in payload:
            if not isinstance(item, list) or len(item) != 2:
                continue
            symbol, venues = item
            parsed = []
            for venue in venues:
                if not isinstance(venue, list) or len(venue) != 2:
                    continue
                venue_name, data = venue
                parsed.append(
                    {
                        "venue": venue_name,
                        "funding_rate": safe_float(data.get("fundingRate")),
                        "funding_interval_hours": safe_float(data.get("fundingIntervalHours"), 1.0),
                        "next_funding_time": data.get("nextFundingTime"),
                    }
                )
            results[str(symbol)] = parsed
        return results
