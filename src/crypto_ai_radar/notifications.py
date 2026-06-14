from __future__ import annotations

import os
from typing import Any

import requests


def send_webhook(config: dict[str, Any], title: str, markdown: str) -> tuple[bool, str]:
    env_name = config.get("webhook_url_env", "RADAR_WEBHOOK_URL")
    kind_env = config.get("webhook_kind_env", "RADAR_WEBHOOK_KIND")
    url = os.getenv(str(env_name), "")
    kind = os.getenv(str(kind_env), "generic").strip().lower()
    max_chars = int(config.get("max_chars", 6000))

    if not url:
        return False, f"{env_name} is empty"

    content = markdown[:max_chars]
    if kind == "discord":
        payload = {"content": f"**{title}**\n{content}"}
    elif kind == "slack":
        payload = {"text": f"*{title}*\n{content}"}
    else:
        payload = {"title": title, "text": content, "markdown": content}

    response = requests.post(url, json=payload, timeout=20)
    response.raise_for_status()
    return True, f"sent to {kind} webhook"
