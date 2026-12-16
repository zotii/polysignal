"""Discord B2B webhook embed delivery."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

import httpx

from polysignal.engine.models import Signal, SignalKind

logger = logging.getLogger(__name__)

_DISCORD_COLORS: dict[SignalKind, int] = {
    SignalKind.FRESH_INSIDER: 0xF59E0B,
    SignalKind.SMART_WALLET: 0x10B981,
    SignalKind.CONVICTION_WHALE: 0xA78BFA,
    SignalKind.ODDS_SPIKE: 0x38BDF8,
}


def build_discord_embed(signal: Signal, signal_id: int | None = None) -> dict[str, Any]:
    """Build a Discord webhook JSON payload for a Signal."""
    title_prefix = {
        SignalKind.FRESH_INSIDER: "FRESH INSIDER",
        SignalKind.SMART_WALLET: "SMART WALLET",
        SignalKind.CONVICTION_WHALE: "WHALE CONVICTION",
        SignalKind.ODDS_SPIKE: "ODDS SPIKE",
    }[signal.kind]

    fields = [
        {"name": "Outcome", "value": f"{signal.side} **{signal.outcome}**", "inline": True},
        {
            "name": "Odds",
            "value": (
                f"{signal.previous_price * 100:.1f}c -> **{signal.price * 100:.1f}c**"
                if signal.previous_price is not None
                else f"**{signal.price * 100:.1f}c**"
            ),
            "inline": True,
        },
        {
            "name": "Size" if signal.notional_usdc > 0 else "Score",
            "value": f"**${signal.notional_usdc:,.0f}**" if signal.notional_usdc > 0 else f"**{signal.severity}/99**",
            "inline": True,
        },
    ]
    if signal.wallet:
        fields.append(
            {
                "name": "Wallet",
                "value": f"[{signal.wallet_label}]({signal.wallet_profile_url})",
                "inline": True,
            }
        )
    if signal.reason_lines:
        fields.append(
            {
                "name": "Why It Triggered",
                "value": "\n".join(f"• {line}" for line in signal.reason_lines[:3]),
                "inline": False,
            }
        )

    iso_ts = datetime.fromtimestamp(signal.detected_at, tz=timezone.utc).isoformat()
    id_tag = f"#{signal_id} • " if signal_id is not None else ""
    return {
        "username": "PolySignal Alerts",
        "embeds": [
            {
                "title": f"[{title_prefix}] {signal.market_title[:220]}",
                "url": signal.polymarket_url,
                "color": _DISCORD_COLORS.get(signal.kind, 0x38BDF8),
                "fields": fields,
                "footer": {"text": f"PolySignal {id_tag}Score {signal.severity}/99"},
                "timestamp": iso_ts,
            }
        ],
    }


class DiscordWebhookSink:
    """Async sender for Discord channel webhooks."""

    def __init__(self, timeout: float = 10.0) -> None:
        self._client = httpx.AsyncClient(timeout=timeout)

    async def close(self) -> None:
        await self._client.aclose()

    async def send(self, webhook_url: str, signal: Signal, signal_id: int | None = None) -> bool:
        if not webhook_url:
            return False
        payload = build_discord_embed(signal, signal_id=signal_id)
        try:
            resp = await self._client.post(webhook_url, json=payload)
            if resp.status_code >= 400:
                logger.warning("Discord webhook returned %s: %s", resp.status_code, resp.text[:200])
                return False
            return True
        except Exception as exc:
            logger.warning("Discord webhook delivery failed: %s", exc)
            return False
