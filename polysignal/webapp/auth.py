"""Telegram WebApp initData HMAC-SHA256 verification."""

from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import dataclass
from urllib.parse import parse_qsl


@dataclass(slots=True)
class WebAppUser:
    """Verified Telegram WebApp user identity."""

    telegram_id: int
    username: str = ""


def verify_telegram_init_data(init_data: str, bot_token: str) -> WebAppUser | None:
    """Validate Telegram Mini App initData string using HMAC-SHA256."""
    if not init_data or not bot_token:
        return None

    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = pairs.pop("hash", "")
    if not received_hash:
        return None

    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret_key = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    expected_hash = hmac.new(
        secret_key, data_check_string.encode("utf-8"), hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(expected_hash, received_hash):
        return None

    raw_user = pairs.get("user")
    if not raw_user:
        return None
    try:
        user_obj = json.loads(raw_user)
        tg_id = int(user_obj["id"])
        username = str(user_obj.get("username") or "")
        return WebAppUser(telegram_id=tg_id, username=username)
    except (KeyError, TypeError, ValueError, json.JSONDecodeError):
        return None
