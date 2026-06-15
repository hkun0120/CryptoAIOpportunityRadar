from __future__ import annotations

import os
from typing import Any

from crypto_ai_radar.collectors.defillama import DeFiLlamaClient
from crypto_ai_radar.collectors.dune import collect_latest_results
from crypto_ai_radar.collectors.hyperliquid import HyperliquidClient
from crypto_ai_radar.collectors.local_files import load_airdrop_projects, load_wallets
from crypto_ai_radar.llm import attach_llm_summary, build_rules_summary
from crypto_ai_radar.market import build_market_state
from crypto_ai_radar.models import RadarReport, SourceStatus
from crypto_ai_radar.scoring import rank_funding, rank_high_yields, rank_yields
from crypto_ai_radar.utils import now_in_timezone


def run_radar(config: dict[str, Any], use_llm: bool = True) -> RadarReport:
    statuses: list[SourceStatus] = []
    defillama = DeFiLlamaClient()
    hyperliquid = HyperliquidClient()

    market_config = config.get("market", {})
    price_assets = market_config.get("price_assets", [])
    asset_ids = [item["id"] for item in price_assets if item.get("id")]

    prices: dict[str, Any] = {}
    stablecoins: dict[str, Any] = {}
    chain_tvl: list[dict[str, Any]] = []
    revenue: dict[str, Any] = {}
    funding_rows: list[dict[str, Any]] = []
    yield_rows: list[dict[str, Any]] = []
    external_signals: list[dict[str, Any]] = []

    try:
        prices = defillama.prices(asset_ids)
        statuses.append(SourceStatus("DeFiLlama prices", True, f"{len(prices)} assets"))
    except Exception as exc:
        statuses.append(SourceStatus("DeFiLlama prices", False, str(exc)))

    try:
        stablecoins = defillama.stablecoin_summary()
        statuses.append(SourceStatus("DeFiLlama stablecoins", True, "stablecoin supply loaded"))
    except Exception as exc:
        stablecoins = {"total_usd": None, "change_7d_pct": None, "chains": [], "top_assets": []}
        statuses.append(SourceStatus("DeFiLlama stablecoins", False, str(exc)))

    try:
        chain_tvl = defillama.chain_tvl_changes(market_config.get("chains", []))
        statuses.append(SourceStatus("DeFiLlama chain TVL", True, f"{len(chain_tvl)} chains"))
    except Exception as exc:
        chain_tvl = []
        statuses.append(SourceStatus("DeFiLlama chain TVL", False, str(exc)))

    try:
        revenue = defillama.protocol_revenue(int(market_config.get("revenue_top_n", 10)))
        statuses.append(SourceStatus("DeFiLlama revenue", True, "protocol revenue loaded"))
    except Exception as exc:
        revenue = {"top_protocols": []}
        statuses.append(SourceStatus("DeFiLlama revenue", False, str(exc)))

    try:
        funding_rows = hyperliquid.perp_contexts()
        statuses.append(SourceStatus("Hyperliquid funding", True, f"{len(funding_rows)} perps"))
    except Exception as exc:
        funding_rows = []
        statuses.append(SourceStatus("Hyperliquid funding", False, str(exc)))

    try:
        yield_rows = defillama.yield_pools()
        statuses.append(SourceStatus("DeFiLlama yields", True, f"{len(yield_rows)} pools"))
    except Exception as exc:
        yield_rows = []
        statuses.append(SourceStatus("DeFiLlama yields", False, str(exc)))

    funding = rank_funding(funding_rows, config.get("funding", {}))
    yields = rank_yields(yield_rows, config.get("yields", {}))
    high_yields = rank_high_yields(yield_rows, config.get("yield_hunting", {}))

    wallets, wallet_detail = load_wallets(config.get("local_inputs", {}).get("wallets_file", "data/wallets.yaml"))
    statuses.append(SourceStatus("Wallet watchlist", bool(wallets), wallet_detail))

    airdrops, airdrop_detail = load_airdrop_projects(
        config.get("local_inputs", {}).get("airdrop_projects_file", "data/airdrop_projects.yaml")
    )
    statuses.append(SourceStatus("Airdrop/project watchlist", bool(airdrops), airdrop_detail))

    dune_config = config.get("dune", {})
    if dune_config.get("enabled"):
        api_key = os.getenv(str(dune_config.get("api_key_env", "DUNE_API_KEY")), "")
        if api_key:
            try:
                external_signals = collect_latest_results(dune_config, api_key)
                statuses.append(SourceStatus("Dune", True, f"{len(external_signals)} configured queries"))
            except Exception as exc:
                statuses.append(SourceStatus("Dune", False, str(exc)))
        else:
            statuses.append(SourceStatus("Dune", False, f"{dune_config.get('api_key_env', 'DUNE_API_KEY')} is empty"))

    market = build_market_state(prices, price_assets, stablecoins, chain_tvl, revenue, funding)
    summary, traps = build_rules_summary(market, funding, yields, wallets, airdrops, high_yields)

    generated_at = now_in_timezone(config.get("timezone", "Asia/Shanghai")).strftime("%Y-%m-%d %H:%M:%S %Z")
    report = RadarReport(
        generated_at=generated_at,
        market=market,
        funding=funding,
        yields=yields,
        high_yields=high_yields,
        wallets=wallets,
        airdrops=airdrops,
        external_signals=external_signals,
        summary=summary,
        traps=traps,
        source_status=statuses,
    )
    if use_llm:
        report = attach_llm_summary(config.get("llm", {}), report)
    return report
