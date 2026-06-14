from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def load_wallets(path: str) -> tuple[list[dict[str, Any]], str]:
    payload, detail = load_yaml(path)
    wallets = payload.get("wallets", []) if isinstance(payload, dict) else []
    return normalize_scores(wallets), detail


def load_airdrop_projects(path: str) -> tuple[list[dict[str, Any]], str]:
    payload, detail = load_yaml(path)
    projects = payload.get("projects", []) if isinstance(payload, dict) else []
    return normalize_scores(projects), detail


def load_yaml(path: str) -> tuple[dict[str, Any], str]:
    file_path = Path(path)
    if not file_path.exists():
        return {}, f"{file_path} not found; copy the .example.yaml file to enable this section"
    with file_path.open("r", encoding="utf-8") as f:
        payload = yaml.safe_load(f) or {}
    return payload, f"loaded {file_path}"


def normalize_scores(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    for item in items:
        score = item.get("manual_score")
        try:
            item["manual_score"] = max(0, min(100, float(score)))
        except (TypeError, ValueError):
            item["manual_score"] = 50
    return sorted(items, key=lambda row: row.get("manual_score", 0), reverse=True)
