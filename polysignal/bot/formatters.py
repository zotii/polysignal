"""Safe HTML message formatters and inline keyboards for Telegram."""

from __future__ import annotations

import html
from datetime import datetime, timezone

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from polysignal.engine.models import Signal, SignalKind

_KIND_BADGES: dict[SignalKind, str] = {
    SignalKind.FRESH_INSIDER: "🚨 <b>FRESH INSIDER</b>",
    SignalKind.SMART_WALLET: "🧠 <b>SMART WALLET</b>",
    SignalKind.CONVICTION_WHALE: "🐋 <b>WHALE CONVICTION</b>",
    SignalKind.ODDS_SPIKE: "⚡ <b>ODDS SPIKE</b>",
}


def format_signal_html(
    signal: Signal,
    signal_id: int | None = None,
    *,
    delayed_minutes: int = 0,
    bot_username: str = "",
) -> str:
    """Format a Signal into clean, XSS-safe Telegram HTML."""
    badge = _KIND_BADGES.get(signal.kind, f"<b>{html.escape(signal.kind.value)}</b>")
    title = html.escape(signal.market_title)
    outcome = html.escape(signal.outcome or "Outcome")
    side = html.escape(signal.side)
    score = signal.severity

    if signal.previous_price is not None:
        odds_line = f"{signal.previous_price * 100:.1f}c → <b>{signal.price * 100:.1f}c</b>"
    else:
        odds_line = f"<b>{signal.price * 100:.1f}c</b>"

    lines = [
        f"{badge}  |  Score <b>{score}/99</b>",
        f"<a href=\"{html.escape(signal.polymarket_url)}\">{title}</a>",
        "",
        f"• Action: <b>{side} {outcome}</b> @ {odds_line}",
    ]
    if signal.notional_usdc > 0:
        lines.append(f"• Size: <b>${signal.notional_usdc:,.0f}</b>")

    if signal.wallet:
        w_label = html.escape(signal.wallet_label)
        w_url = html.escape(signal.wallet_profile_url)
        lines.append(f"• Wallet: <a href=\"{w_url}\">{w_label}</a>")

    if signal.reason_lines:
        lines.append("")
        for reason in signal.reason_lines[:3]:
            lines.append(f"› {html.escape(reason)}")

    ts_str = datetime.fromtimestamp(signal.detected_at, tz=timezone.utc).strftime("%H:%M:%S UTC")
    id_str = f"#{signal_id} • " if signal_id is not None else ""
    lines.append("")
    if delayed_minutes > 0:
        cta = f"@{html.escape(bot_username)}" if bot_username else "PolySignal Pro"
        lines.append(f"⏳ <i>Delayed {delayed_minutes}m • Instant &lt;2s alerts in {cta}</i>")
    else:
        lines.append(f"<code>{id_str}{ts_str}</code>")

    return "\n".join(lines)


def build_signal_keyboard(signal: Signal, signal_id: int | None = None) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="Open on Polymarket", url=signal.polymarket_url)],
    ]
    if signal_id is not None:
        buttons[0].append(
            InlineKeyboardButton(text="PNG Receipt Card", callback_data=f"card:{signal_id}")
        )
    return InlineKeyboardMarkup(inline_keyboard=buttons)
