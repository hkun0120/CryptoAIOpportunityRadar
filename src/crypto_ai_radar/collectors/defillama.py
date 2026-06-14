from __future__ import annotations

from collections import defaultdict
from typing import Any

from crypto_ai_radar.http import HttpClient
from crypto_ai_radar.utils import pct_change, safe_float


class DeFiLlamaClient:
    def __init__(self, http: HttpClient | None = None):
        self.http = http or HttpClient()

    def prices(self, asset_ids: list[str]) -> dict[str, dict[str, Any]]:
        if not asset_ids:
            return {}
        joined = ",".join(asset_ids)
        payload = self.http.get_json(f"https://coins.llama.fi/prices/current/{joined}")
        return payload.get("coins", {})

    def yield_pools(self) -> list[dict[str, Any]]:
        payload = self.http.get_json("https://yields.llama.fi/pools")
        return payload.get("data", [])

    def stablecoin_summary(self) -> dict[str, Any]:
        payload = self.http.get_json("https://stablecoins.llama.fi/stablecoins", params={"includePrices": "true"})
        assets = payload.get("peggedAssets", [])

        total_current = 0.0
        total_prev_week = 0.0
        chain_current: dict[str, float] = defaultdict(float)
        chain_prev_week: dict[str, float] = defaultdict(float)
        top_assets = []

        for asset in assets:
            current = safe_float((asset.get("circulating") or {}).get("peggedUSD"))
            prev_week = safe_float((asset.get("circulatingPrevWeek") or {}).get("peggedUSD"))
            if current <= 0:
                continue
            total_current += current
            total_prev_week += prev_week
            top_assets.append(
                {
                    "symbol": asset.get("symbol"),
                    "name": asset.get("name"),
                    "current_usd": current,
                    "change_7d_pct": pct_change(current, prev_week),
                    "peg_type": asset.get("pegType"),
                    "peg_mechanism": asset.get("pegMechanism"),
                    "price": asset.get("price"),
                }
            )

            for chain, values in (asset.get("chainCirculating") or {}).items():
                current_chain = safe_float(((values or {}).get("current") or {}).get("peggedUSD"))
                prev_chain = safe_float(((values or {}).get("circulatingPrevWeek") or {}).get("peggedUSD"))
                chain_current[chain] += current_chain
                chain_prev_week[chain] += prev_chain

        chains = []
        for chain, current in chain_current.items():
            if current <= 0:
                continue
            chains.append(
                {
                    "chain": chain,
                    "current_usd": current,
                    "change_7d_pct": pct_change(current, chain_prev_week.get(chain, 0.0)),
                }
            )

        return {
            "total_usd": total_current,
            "change_7d_pct": pct_change(total_current, total_prev_week),
            "top_assets": sorted(top_assets, key=lambda item: item["current_usd"], reverse=True)[:12],
            "chains": sorted(chains, key=lambda item: item["current_usd"], reverse=True)[:20],
        }

    def chain_tvl_changes(self, chains: list[str]) -> list[dict[str, Any]]:
        results = []
        for chain in chains:
            history = self.http.get_json(f"https://api.llama.fi/v2/historicalChainTvl/{chain}")
            points = [item for item in history if safe_float(item.get("tvl")) > 0]
            if not points:
                results.append({"chain": chain, "tvl_usd": 0.0, "change_7d_pct": None})
                continue
            latest = points[-1]
            previous = points[-8] if len(points) >= 8 else points[0]
            latest_tvl = safe_float(latest.get("tvl"))
            previous_tvl = safe_float(previous.get("tvl"))
            results.append(
                {
                    "chain": chain,
                    "tvl_usd": latest_tvl,
                    "change_7d_pct": pct_change(latest_tvl, previous_tvl),
                }
            )
        return results

    def protocol_revenue(self, top_n: int = 10) -> dict[str, Any]:
        payload = self.http.get_json(
            "https://api.llama.fi/overview/fees",
            params={
                "excludeTotalDataChart": "true",
                "excludeTotalDataChartBreakdown": "true",
                "dataType": "dailyRevenue",
            },
        )
        protocols = []
        for item in payload.get("protocols", []):
            total_24h = safe_float(item.get("total24h"))
            total_7d = safe_float(item.get("total7d"))
            if total_24h <= 0 and total_7d <= 0:
                continue
            protocols.append(
                {
                    "name": item.get("displayName") or item.get("name"),
                    "category": item.get("category"),
                    "chains": item.get("chains") or [],
                    "total_24h_usd": total_24h,
                    "total_7d_usd": total_7d,
                    "change_7d_over_7d_pct": item.get("change_7dover7d"),
                }
            )
        return {
            "total_24h_usd": safe_float(payload.get("total24h")),
            "total_7d_usd": safe_float(payload.get("total7d")),
            "change_7d_pct": payload.get("change_7d"),
            "top_protocols": sorted(protocols, key=lambda item: item["total_24h_usd"], reverse=True)[:top_n],
        }
