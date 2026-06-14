from __future__ import annotations

from statistics import mean
from typing import Any

from crypto_ai_radar.models import FundingOpportunity
from crypto_ai_radar.utils import safe_float


def build_market_state(
    prices: dict[str, dict[str, Any]],
    price_assets: list[dict[str, str]],
    stablecoins: dict[str, Any],
    chain_tvl: list[dict[str, Any]],
    revenue: dict[str, Any],
    funding: list[FundingOpportunity],
) -> dict[str, Any]:
    price_rows = []
    for asset in price_assets:
        asset_id = asset["id"]
        payload = prices.get(asset_id) or {}
        price_rows.append(
            {
                "symbol": asset["symbol"],
                "price": payload.get("price"),
                "confidence": payload.get("confidence"),
                "timestamp": payload.get("timestamp"),
            }
        )

    chain_changes = [safe_float(item.get("change_7d_pct")) for item in chain_tvl if item.get("change_7d_pct") is not None]
    avg_chain_tvl_change = mean(chain_changes) if chain_changes else None
    positive_funding = [
        item.annualized_funding
        for item in funding
        if item.annualized_funding > 0 and item.final_decision != "放弃" and item.liquidity_score >= 20
    ]
    avg_positive_funding = mean(positive_funding) if positive_funding else 0.0
    stable_7d = stablecoins.get("change_7d_pct")
    revenue_7d = revenue.get("change_7d_pct")

    regime, reasons = classify_market(stable_7d, avg_chain_tvl_change, revenue_7d, avg_positive_funding, chain_tvl)

    return {
        "regime": regime,
        "reasons": reasons,
        "prices": price_rows,
        "stablecoins": stablecoins,
        "chain_tvl": chain_tvl,
        "protocol_revenue": revenue,
        "avg_chain_tvl_change_7d_pct": avg_chain_tvl_change,
        "avg_positive_funding_annualized": avg_positive_funding,
    }


def classify_market(
    stable_7d: float | None,
    chain_tvl_7d: float | None,
    revenue_7d: float | None,
    avg_positive_funding: float,
    chain_tvl: list[dict[str, Any]],
) -> tuple[str, list[str]]:
    reasons: list[str] = []
    stable = safe_float(stable_7d)
    tvl = safe_float(chain_tvl_7d)
    revenue = safe_float(revenue_7d)
    hot_chains = {
        item.get("chain"): item.get("change_7d_pct")
        for item in chain_tvl
        if item.get("change_7d_pct") is not None and safe_float(item.get("change_7d_pct")) > 5
    }

    if stable > 1.0 and tvl > 2.0 and revenue > 5.0:
        reasons.extend(["稳定币 7 日净增", "主要链 TVL 扩张", "协议收入改善"])
        return "风险偏好上升", reasons
    if stable < -1.0 and avg_positive_funding > 0.30:
        reasons.extend(["稳定币 7 日净流出", "正 funding 偏高，杠杆拥挤"])
        return "去杠杆风险", reasons
    if hot_chains and avg_positive_funding > 0.20:
        reasons.extend([f"高增长链：{', '.join(list(hot_chains.keys())[:3])}", "资金费率偏热"])
        return "山寨/链上活跃升温", reasons
    if abs(stable) < 0.5 and abs(tvl) < 1.5:
        reasons.extend(["稳定币供给变化不大", "主要链 TVL 变化有限"])
        return "主流币震荡/稳定币观望", reasons
    reasons.extend(["信号混合，暂不适合强结论"])
    return "混合状态", reasons
