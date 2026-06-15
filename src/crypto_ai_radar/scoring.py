from __future__ import annotations

from math import log10
from typing import Any

from crypto_ai_radar.models import FundingOpportunity, YieldOpportunity
from crypto_ai_radar.utils import clamp, safe_float


def score_funding(row: dict[str, Any], config: dict[str, Any]) -> FundingOpportunity:
    symbol = str(row.get("symbol") or "")
    funding_rate = safe_float(row.get("funding_rate_hourly"))
    annualized = funding_rate * 24 * 365
    oi_usd = safe_float(row.get("open_interest_usd"))
    volume_usd = safe_float(row.get("day_volume_usd"))
    premium = safe_float(row.get("premium"))
    price_change_24h = row.get("price_change_24h_pct")
    known_spot = {str(item).upper() for item in config.get("known_spot_symbols", [])}
    spot_available = symbol.upper() in known_spot

    min_volume = safe_float(config.get("min_day_volume_usd"), 5_000_000)
    min_oi = safe_float(config.get("min_open_interest_usd"), 2_000_000)
    min_abs_annualized = safe_float(config.get("min_abs_annualized_funding"), 0.15)
    strong_abs_annualized = safe_float(config.get("strong_abs_annualized_funding"), 0.35)

    liquidity_score = clamp((min(volume_usd / 100_000_000, 1.0) * 60) + (min(oi_usd / 100_000_000, 1.0) * 40))

    risk = 35.0
    risks: list[str] = []
    if abs(annualized) < min_abs_annualized:
        risk += 20
        risks.append("资金费率年化不足以覆盖执行成本")
    if volume_usd < min_volume:
        risk += 25
        risks.append("24h 成交额偏低")
    if oi_usd < min_oi:
        risk += 20
        risks.append("持仓量偏低")
    if abs(premium) > 0.002:
        risk += 10
        risks.append("基差/溢价偏大")
    if price_change_24h is not None and abs(safe_float(price_change_24h)) > 12:
        risk += 12
        risks.append("24h 波动过大，插针风险更高")
    if not spot_available:
        risk += 20
        risks.append("未确认可低成本现货对冲")
    risk -= liquidity_score * 0.12
    risk = clamp(risk)

    if funding_rate > 0:
        hedge_direction = "做空永续 + 买入现货"
    elif funding_rate < 0:
        hedge_direction = "做多永续 + 做空/借出现货"
    else:
        hedge_direction = "无明显 funding 方向"

    if not risks:
        risks.append("主要风险在执行滑点、保证金管理和交易所风险")

    if abs(annualized) < min_abs_annualized or risk >= 75:
        decision = "放弃"
    elif risk <= 45 and abs(annualized) >= strong_abs_annualized and spot_available:
        decision = "小仓试错"
    else:
        decision = "观察"

    return FundingOpportunity(
        symbol=symbol,
        exchange="Hyperliquid",
        mark_price=safe_float(row.get("mark_price")),
        funding_rate_hourly=funding_rate,
        annualized_funding=annualized,
        open_interest_usd=oi_usd,
        day_volume_usd=volume_usd,
        premium=premium,
        price_change_24h_pct=price_change_24h,
        spot_available=spot_available,
        hedge_cost_note="需要人工确认现货深度、费率、借币费和转账成本",
        liquidity_score=round(liquidity_score, 2),
        risk_score=round(risk, 2),
        final_decision=decision,
        hedge_direction=hedge_direction,
        main_risks=risks[:4],
    )


def score_yield_pool(pool: dict[str, Any], config: dict[str, Any]) -> YieldOpportunity:
    project = str(pool.get("project") or "")
    symbol = str(pool.get("symbol") or "")
    tvl = safe_float(pool.get("tvlUsd"))
    apy = safe_float(pool.get("apy"))
    apy_base = safe_float(pool.get("apyBase"))
    apy_reward = safe_float(pool.get("apyReward"))
    apy_change_7d = pool.get("apyPct7D")
    stablecoin = bool(pool.get("stablecoin"))
    il_risk = str(pool.get("ilRisk") or "unknown")
    exposure = str(pool.get("exposure") or "unknown")
    outlier = bool(pool.get("outlier"))

    min_tvl = safe_float(config.get("min_tvl_usd"), 5_000_000)
    min_apy = safe_float(config.get("min_apy_pct"), 3.0)
    max_apy = safe_float(config.get("max_apy_pct"), 40.0)
    small_min_tvl = safe_float(config.get("small_position_min_tvl_usd"), 100_000_000)
    small_max_apy = safe_float(config.get("small_position_max_apy_pct"), 8.0)
    blue_chip_projects = {str(item).lower() for item in config.get("blue_chip_projects", [])}
    is_blue_chip = project.lower() in blue_chip_projects
    common_symbols = {"USDC", "USDT", "DAI", "USDS", "SUSDS", "GHO", "SGHO", "PYUSD", "USDE", "SUSDE", "FRAX"}
    complex_symbol = len(symbol) > 12 and symbol.upper() not in common_symbols
    reward_dominated = bool(apy_reward and apy_reward > apy_base)

    risk = 35.0
    risks: list[str] = []

    if tvl < min_tvl:
        risk += 25
        risks.append("TVL 偏低，退出流动性需要人工确认")
    else:
        risk -= min(log10(max(tvl, 1)) * 1.6, 12.0)
    if is_blue_chip:
        risk -= 5
    else:
        risk += 12
        risks.append("协议不在保守白名单，需先确认审计、权限和历史风险")
    if apy < min_apy:
        risk += 12
        risks.append("收益不足")
    if apy > max_apy:
        risk += 25
        risks.append("APY 异常偏高，可能来自短期补贴或统计异常")
    if complex_symbol:
        risk += 6
        risks.append("池子/凭证命名复杂，需确认底层资产和退出路径")
    if not stablecoin:
        risk += 12
        risks.append("非稳定币敞口")
    if il_risk.lower() not in {"no", "none"}:
        risk += 15
        risks.append("存在无常损失或组合敞口")
    if exposure.lower() not in {"single", "stablecoins"}:
        risk += 8
        risks.append("资产敞口不是单币/稳定币")
    if outlier:
        risk += 35
        risks.append("DeFiLlama 标记为 outlier")
    if reward_dominated:
        risk += 8
        risks.append("收益主要依赖奖励代币")
    if apy_change_7d is not None and abs(safe_float(apy_change_7d)) > 15:
        risk += 8
        risks.append("7 日 APY 波动较大")

    risk = clamp(risk)
    if not risks:
        risks.append("仍需确认脱锚历史、真实收益来源、额度和退出路径")

    if risk >= 72 or apy < min_apy:
        decision = "放弃"
    elif (
        stablecoin
        and is_blue_chip
        and not complex_symbol
        and not reward_dominated
        and risk <= 42
        and tvl >= small_min_tvl
        and apy <= small_max_apy
    ):
        decision = "小仓试错"
    else:
        decision = "观察"

    return YieldOpportunity(
        project=project,
        chain=str(pool.get("chain") or ""),
        symbol=symbol,
        tvl_usd=tvl,
        apy_pct=apy,
        apy_base_pct=apy_base,
        apy_reward_pct=apy_reward,
        apy_change_7d_pct=apy_change_7d,
        stablecoin=stablecoin,
        il_risk=il_risk,
        exposure=exposure,
        risk_score=round(risk, 2),
        final_decision=decision,
        main_risks=risks[:4],
    )


def rank_funding(rows: list[dict[str, Any]], config: dict[str, Any]) -> list[FundingOpportunity]:
    scored = [score_funding(row, config) for row in rows if row.get("symbol")]
    candidates = [
        item
        for item in scored
        if abs(item.annualized_funding) >= safe_float(config.get("min_abs_annualized_funding"), 0.15)
    ]
    candidates.sort(key=lambda item: (decision_rank(item.final_decision), -abs(item.annualized_funding), item.risk_score))
    return candidates[: int(config.get("max_results", 20))]


def rank_yields(pools: list[dict[str, Any]], config: dict[str, Any]) -> list[YieldOpportunity]:
    allowed_chains = {str(item) for item in config.get("allow_chains", [])}
    stablecoin_focus = bool(config.get("stablecoin_focus", True))
    filtered = []
    for pool in pools:
        if allowed_chains and str(pool.get("chain")) not in allowed_chains:
            continue
        if stablecoin_focus and not pool.get("stablecoin"):
            continue
        if safe_float(pool.get("tvlUsd")) <= 0:
            continue
        if bool(pool.get("outlier")):
            continue
        filtered.append(pool)

    deduped: dict[tuple[str, str, str], dict[str, Any]] = {}
    for pool in filtered:
        key = (str(pool.get("project")), str(pool.get("chain")), str(pool.get("symbol")))
        existing = deduped.get(key)
        if existing is None or safe_float(pool.get("apy")) > safe_float(existing.get("apy")):
            deduped[key] = pool

    scored = [score_yield_pool(pool, config) for pool in deduped.values()]
    scored = [item for item in scored if item.apy_pct >= safe_float(config.get("min_apy_pct"), 3.0)]
    scored.sort(key=lambda item: (decision_rank(item.final_decision), item.risk_score, -item.apy_pct, -item.tvl_usd))
    return scored[: int(config.get("max_results", 20))]


def rank_high_yields(pools: list[dict[str, Any]], config: dict[str, Any]) -> list[YieldOpportunity]:
    allowed_chains = {str(item) for item in config.get("allow_chains", [])}
    stablecoin_focus = bool(config.get("stablecoin_focus", False))
    min_tvl = safe_float(config.get("min_tvl_usd"), 1_000_000)
    min_apy = safe_float(config.get("min_apy_pct"), 8.0)
    max_apy = safe_float(config.get("max_apy_pct"), 80.0)

    filtered = []
    for pool in pools:
        if allowed_chains and str(pool.get("chain")) not in allowed_chains:
            continue
        if stablecoin_focus and not pool.get("stablecoin"):
            continue
        if bool(pool.get("outlier")):
            continue
        tvl = safe_float(pool.get("tvlUsd"))
        apy = safe_float(pool.get("apy"))
        if tvl < min_tvl or apy < min_apy or apy > max_apy:
            continue
        filtered.append(pool)

    deduped: dict[tuple[str, str, str], dict[str, Any]] = {}
    for pool in filtered:
        key = (str(pool.get("project")), str(pool.get("chain")), str(pool.get("symbol")))
        existing = deduped.get(key)
        if existing is None or safe_float(pool.get("tvlUsd")) > safe_float(existing.get("tvlUsd")):
            deduped[key] = pool

    scored = [score_yield_pool(pool, config) for pool in deduped.values()]
    if bool(config.get("force_observe", True)):
        for item in scored:
            if item.final_decision == "小仓试错":
                item.final_decision = "观察"
            item.main_risks = ["高收益观察池，必须人工复核后再考虑"] + item.main_risks[:3]
    scored.sort(key=lambda item: (item.risk_score, -item.apy_pct, -item.tvl_usd))
    return scored[: int(config.get("max_results", 20))]


def decision_rank(decision: str) -> int:
    order = {"小仓试错": 0, "观察": 1, "放弃": 2}
    return order.get(decision, 9)
