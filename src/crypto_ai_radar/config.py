from __future__ import annotations

import copy
import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv


DEFAULT_CONFIG: dict[str, Any] = {
    "timezone": "Asia/Shanghai",
    "output_dir": "reports",
    "data_dir": "data",
    "market": {
        "price_assets": [
            {"symbol": "BTC", "id": "coingecko:bitcoin"},
            {"symbol": "ETH", "id": "coingecko:ethereum"},
            {"symbol": "BNB", "id": "coingecko:binancecoin"},
            {"symbol": "SOL", "id": "coingecko:solana"},
        ],
        "chains": ["Ethereum", "Solana", "BSC", "Base", "Arbitrum", "Hyperliquid L1"],
        "revenue_top_n": 10,
    },
    "funding": {
        "max_results": 20,
        "min_abs_annualized_funding": 0.15,
        "strong_abs_annualized_funding": 0.35,
        "min_day_volume_usd": 5_000_000,
        "min_open_interest_usd": 2_000_000,
        "known_spot_symbols": [
            "BTC",
            "ETH",
            "SOL",
            "BNB",
            "HYPE",
            "XRP",
            "DOGE",
            "AVAX",
            "LINK",
            "ARB",
            "OP",
            "SUI",
            "APT",
        ],
    },
    "yields": {
        "max_results": 20,
        "min_tvl_usd": 5_000_000,
        "min_apy_pct": 3.0,
        "max_apy_pct": 40.0,
        "small_position_min_tvl_usd": 100_000_000,
        "small_position_max_apy_pct": 8.0,
        "stablecoin_focus": True,
        "blue_chip_projects": [
            "aave-v3",
            "morpho-blue",
            "sky-lending",
            "spark-savings",
            "fluid-lending",
            "maple",
            "curve-dex",
            "pendle",
            "convex-finance",
            "compound-v3",
        ],
        "allow_chains": ["Ethereum", "Arbitrum", "Base", "Optimism", "Solana", "BSC", "Polygon", "Avalanche"],
    },
    "yield_hunting": {
        "max_results": 20,
        "min_tvl_usd": 1_000_000,
        "min_apy_pct": 8.0,
        "max_apy_pct": 80.0,
        "stablecoin_focus": False,
        "force_observe": True,
        "allow_chains": ["Ethereum", "Arbitrum", "Base", "Optimism", "Solana", "BSC", "Polygon", "Avalanche"],
    },
    "local_inputs": {
        "wallets_file": "data/wallets.yaml",
        "airdrop_projects_file": "data/airdrop_projects.yaml",
    },
    "dune": {
        "enabled": False,
        "api_key_env": "DUNE_API_KEY",
        "latest_result_queries": [],
    },
    "llm": {
        "enabled": True,
        "api_key_env": "LLM_API_KEY",
        "base_url_env": "LLM_BASE_URL",
        "model_env": "LLM_MODEL",
        "timeout_seconds": 45,
    },
    "notifications": {
        "webhook_url_env": "RADAR_WEBHOOK_URL",
        "webhook_kind_env": "RADAR_WEBHOOK_KIND",
        "max_chars": 6000,
    },
}


def load_config(path: str | Path | None = None) -> dict[str, Any]:
    load_dotenv()
    config = copy.deepcopy(DEFAULT_CONFIG)
    config_path = Path(path) if path else Path("config.yaml")
    if config_path.exists():
        with config_path.open("r", encoding="utf-8") as f:
            user_config = yaml.safe_load(f) or {}
        deep_merge(config, user_config)
    normalize_paths(config, config_path.parent if config_path.exists() else Path.cwd())
    return config


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            deep_merge(base[key], value)
        else:
            base[key] = value
    return base


def normalize_paths(config: dict[str, Any], root: Path) -> None:
    for key in ("output_dir", "data_dir"):
        if key in config:
            config[key] = str(resolve_path(config[key], root))

    local_inputs = config.get("local_inputs", {})
    for key in ("wallets_file", "airdrop_projects_file"):
        if key in local_inputs:
            local_inputs[key] = str(resolve_path(local_inputs[key], root))


def resolve_path(path_value: str, root: Path) -> Path:
    path = Path(path_value)
    if path.is_absolute():
        return path
    return (root / path).resolve()


def env_value(config: dict[str, Any], section: str, key: str, default: str = "") -> str:
    env_name = config.get(section, {}).get(key)
    if not env_name:
        return default
    return os.getenv(str(env_name), default)


def env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}
