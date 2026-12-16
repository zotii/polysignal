"""Tests for Pillow PNG receipt card generation and Telegram/Discord formatters."""

from __future__ import annotations

import io

from PIL import Image

from polysignal.bot.formatters import format_signal_html
from polysignal.cards import render_signal_card
from polysignal.discord_sink import build_discord_embed
from polysignal.engine.models import Signal, SignalKind


def test_render_png_card_and_safe_html() -> None:
    sig = Signal(
        signal_hash="h1",
        kind=SignalKind.FRESH_INSIDER,
        severity=92,
        market_title="Will <script>alert(1)</script> happen before 2027?",
        market_slug="test-slug",
        event_slug="test-slug",
        condition_id="0xcond",
        outcome="Yes",
        side="BUY",
        price=0.22,
        previous_price=None,
        notional_usdc=18500.0,
        wallet="0xabcdef1234567890",
        wallet_label="0xabcd...7890",
        wallet_age_hours=1.5,
        wallet_markets_count=1,
        wallet_win_rate=None,
        wallet_total_pnl=None,
        tx_hash="0xtx",
        is_sports=False,
        detected_at=1_797_442_500.0,
        reason_lines=["Wallet age 1.5h", "Concentrated $18,500 BUY on Yes @ 22.0c"],
    )

    png_bytes = render_signal_card(sig, signal_id=42)
    assert png_bytes.startswith(b"\x89PNG\r\n\x1a\n")
    img = Image.open(io.BytesIO(png_bytes))
    assert img.size == (1200, 675)

    html_msg = format_signal_html(sig, signal_id=42, delayed_minutes=5, bot_username="PolySignalBot")
    assert "<script>" not in html_msg
    assert "&lt;script&gt;" in html_msg
    assert "@PolySignalBot" in html_msg

    embed = build_discord_embed(sig, signal_id=42)
    assert len(embed["embeds"]) == 1
    assert embed["embeds"][0]["url"] == "https://polymarket.com/event/test-slug"
