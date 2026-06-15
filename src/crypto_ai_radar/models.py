from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class SourceStatus:
    name: str
    ok: bool
    detail: str = ""


@dataclass
class FundingOpportunity:
    symbol: str
    exchange: str
    mark_price: float
    funding_rate_hourly: float
    annualized_funding: float
    open_interest_usd: float
    day_volume_usd: float
    premium: float
    price_change_24h_pct: float | None
    spot_available: bool
    hedge_cost_note: str
    liquidity_score: float
    risk_score: float
    final_decision: str
    hedge_direction: str
    main_risks: list[str] = field(default_factory=list)


@dataclass
class YieldOpportunity:
    project: str
    chain: str
    symbol: str
    tvl_usd: float
    apy_pct: float
    apy_base_pct: float
    apy_reward_pct: float
    apy_change_7d_pct: float | None
    stablecoin: bool
    il_risk: str
    exposure: str
    risk_score: float
    final_decision: str
    main_risks: list[str] = field(default_factory=list)


@dataclass
class RadarReport:
    generated_at: str
    market: dict[str, Any]
    funding: list[FundingOpportunity]
    yields: list[YieldOpportunity]
    high_yields: list[YieldOpportunity]
    wallets: list[dict[str, Any]]
    airdrops: list[dict[str, Any]]
    external_signals: list[dict[str, Any]]
    summary: str
    traps: list[str]
    source_status: list[SourceStatus]

    def to_dict(self) -> dict[str, Any]:
        return {
            "generated_at": self.generated_at,
            "market": self.market,
            "funding": [asdict(item) for item in self.funding],
            "yields": [asdict(item) for item in self.yields],
            "high_yields": [asdict(item) for item in self.high_yields],
            "wallets": self.wallets,
            "airdrops": self.airdrops,
            "external_signals": self.external_signals,
            "summary": self.summary,
            "traps": self.traps,
            "source_status": [asdict(item) for item in self.source_status],
        }
