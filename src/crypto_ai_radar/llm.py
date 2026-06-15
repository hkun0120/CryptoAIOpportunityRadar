from __future__ import annotations

import os
from typing import Any

from crypto_ai_radar.http import HttpClient
from crypto_ai_radar.models import FundingOpportunity, RadarReport, YieldOpportunity
from crypto_ai_radar.utils import first_sentence, pct, usd


def build_rules_summary(
    market: dict[str, Any],
    funding: list[FundingOpportunity],
    yields: list[YieldOpportunity],
    wallets: list[dict[str, Any]],
    airdrops: list[dict[str, Any]],
    high_yields: list[YieldOpportunity] | None = None,
) -> tuple[str, list[str]]:
    best_funding = [item for item in funding if item.final_decision in {"小仓试错", "观察"}][:3]
    best_yields = [item for item in yields if item.final_decision in {"小仓试错", "观察"}][:3]
    top_wallets = wallets[:2]
    top_airdrops = airdrops[:2]

    lines = [f"当前市场状态：{market.get('regime', '未知')}。"]
    if market.get("reasons"):
        lines.append("主要依据：" + "；".join(market["reasons"][:3]) + "。")

    if best_funding:
        item = best_funding[0]
        lines.append(
            f"Funding 最值得先看 {item.symbol}：年化 {pct(item.annualized_funding)}，"
            f"风险分 {item.risk_score}，建议 {item.final_decision}。"
        )
    if best_yields:
        item = best_yields[0]
        lines.append(
            f"收益池优先看 {item.project}/{item.symbol}：APY {item.apy_pct:.2f}%，"
            f"TVL {usd(item.tvl_usd)}，建议 {item.final_decision}。"
        )
    if high_yields:
        item = high_yields[0]
        lines.append(
            f"高收益观察榜优先复核 {item.project}/{item.symbol}：APY {item.apy_pct:.2f}%，"
            f"TVL {usd(item.tvl_usd)}，风险分 {item.risk_score}。这类机会默认只观察，不直接执行。"
        )
    if top_wallets:
        lines.append(f"钱包画像 watchlist 已加载 {len(wallets)} 个，最高分：{top_wallets[0].get('label') or top_wallets[0].get('address')}。")
    if top_airdrops:
        lines.append(f"空投/项目 watchlist 已加载 {len(airdrops)} 个，最高分：{top_airdrops[0].get('name')}。")

    traps = build_traps(funding, yields, market)
    return "\n".join(lines), traps


def build_traps(
    funding: list[FundingOpportunity],
    yields: list[YieldOpportunity],
    market: dict[str, Any],
) -> list[str]:
    traps: list[str] = []
    high_risk_funding = [item for item in funding if item.risk_score >= 65]
    high_apy = [item for item in yields if item.apy_pct > 25 or item.risk_score >= 65]
    if high_risk_funding:
        item = high_risk_funding[0]
        traps.append(f"{item.symbol} funding 看似高，但风险分 {item.risk_score}，主要问题：{'; '.join(item.main_risks[:2])}。")
    if high_apy:
        item = high_apy[0]
        traps.append(f"{item.project}/{item.symbol} APY 或风险异常，先确认真实收益来源、补贴持续性和退出流动性。")
    if market.get("regime") == "去杠杆风险":
        traps.append("市场处于去杠杆风险状态，避免把短时 funding 当成无风险套利。")
    generic_traps = [
        "任何机会在人工确认前都不应自动实盘，尤其要检查流动性、合约权限、解锁/增发和 CEX 充值压力。",
        "收益池 APY 需要拆成真实借贷/交易收入和代币补贴两部分，补贴结束后收益可能快速塌陷。",
        "AI 概念、RWA、积分活动都要验证真实用户、收入和资金来源，避免只买叙事包装。",
    ]
    for trap in generic_traps:
        if len(traps) >= 3:
            break
        if trap not in traps:
            traps.append(trap)
    while len(traps) < 3:
        traps.append("缺少足够反证前，只把信号当研究线索，不把它当执行指令。")
    return traps[:3]


def maybe_llm_summary(config: dict[str, Any], report_payload: dict[str, Any], fallback_summary: str, fallback_traps: list[str]) -> tuple[str, list[str]]:
    if not config.get("enabled", True):
        return fallback_summary, fallback_traps

    api_key = os.getenv(str(config.get("api_key_env", "LLM_API_KEY")), "")
    base_url = os.getenv(str(config.get("base_url_env", "LLM_BASE_URL")), "https://api.openai.com").rstrip("/")
    model = os.getenv(str(config.get("model_env", "LLM_MODEL")), "")
    if not api_key or not model:
        return fallback_summary, fallback_traps

    prompt = {
        "market": report_payload.get("market", {}),
        "funding_top": report_payload.get("funding", [])[:8],
        "yields_top": report_payload.get("yields", [])[:8],
        "high_yields_top": report_payload.get("high_yields", [])[:8],
        "wallets_top": report_payload.get("wallets", [])[:5],
        "airdrops_top": report_payload.get("airdrops", [])[:5],
    }
    messages = [
        {
            "role": "system",
            "content": (
                "你是链上研究助手，只做研究总结和风控提醒，不给确定性收益承诺，不建议梭哈或自动实盘。"
                "输出中文，分为：今天最值得研究的3个机会、今天最危险的3个陷阱、关键反证。"
                "每个机会只能给 观察/小仓试错/放弃。"
            ),
        },
        {"role": "user", "content": str(prompt)},
    ]

    try:
        client = HttpClient(timeout=int(config.get("timeout_seconds", 45)), retries=0)
        payload = client.post_json(
            f"{base_url}/v1/chat/completions",
            {
                "model": model,
                "messages": messages,
                "temperature": 0.2,
            },
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        )
        text = payload["choices"][0]["message"]["content"]
        traps = fallback_traps
        return first_sentence(text, 2400), traps
    except Exception as exc:
        return f"{fallback_summary}\n\nLLM 总结失败，已使用规则摘要：{exc}", fallback_traps


def attach_llm_summary(config: dict[str, Any], report: RadarReport) -> RadarReport:
    fallback_summary = report.summary
    fallback_traps = report.traps
    summary, traps = maybe_llm_summary(config, report.to_dict(), fallback_summary, fallback_traps)
    report.summary = summary
    report.traps = traps
    return report
