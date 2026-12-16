"""Viral 1200x675 Obsidian Execution Desk PNG receipt cards for X, TikTok, and Telegram."""

from __future__ import annotations

import io
import textwrap
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from polysignal.engine.models import Signal, SignalKind

_BG = "#141416"
_SURFACE = "#1B1B1F"
_ELEVATED = "#242429"
_BORDER = "#2E2E35"
_TEXT = "#F4F4F2"
_MUTED = "#9B9BA3"
_ACCENT = "#F97316"
_BUY = "#22C55E"
_SELL = "#EF4444"
_SPIKE = "#52525B"

_BADGE_STYLE: dict[SignalKind, tuple[str, str]] = {
    SignalKind.FRESH_INSIDER: (_ACCENT, "FRESH INSIDER WALLET"),
    SignalKind.SMART_WALLET: (_BUY, "PROVEN SMART WALLET"),
    SignalKind.CONVICTION_WHALE: (_TEXT, "CONVICTION WHALE"),
    SignalKind.ODDS_SPIKE: (_MUTED, "ODDS VELOCITY SPIKE"),
}

_FONT_CANDIDATES_BOLD = [
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]

_FONT_CANDIDATES_REG = [
    r"C:\Windows\Fonts\segoeui.ttf",
    r"C:\Windows\Fonts\arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def _load_font(size: int, *, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = _FONT_CANDIDATES_BOLD if bold else _FONT_CANDIDATES_REG
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def render_signal_card(signal: Signal, signal_id: int | None = None) -> bytes:
    """Render a crisp 1200x675 Obsidian Execution Desk PNG receipt card."""
    width, height = 1200, 675
    img = Image.new("RGB", (width, height), _BG)
    draw = ImageDraw.Draw(img)

    # Outer Warm Graphite card + Braun left hardware strip
    draw.rounded_rectangle([32, 32, width - 32, height - 32], radius=8, fill=_SURFACE, outline=_BORDER, width=2)

    accent_hex, badge_label = _BADGE_STYLE.get(signal.kind, (_ACCENT, signal.kind.value))
    draw.rectangle([32, 34, 38, height - 34], fill=accent_hex)
    is_buy = str(signal.side).upper() == "BUY"
    sem_color = _BUY if is_buy else _SELL

    font_brand = _load_font(20, bold=True)
    font_badge = _load_font(20, bold=True)
    font_score = _load_font(20, bold=True)
    font_title = _load_font(38, bold=True)
    font_stat_lbl = _load_font(17, bold=False)
    font_stat_val = _load_font(32, bold=True)
    font_reason = _load_font(21, bold=False)
    font_footer = _load_font(18, bold=False)

    # Top header strip
    draw.rounded_rectangle([64, 62, 410, 106], radius=4, fill=_ELEVATED, outline=accent_hex, width=2)
    draw.text((84, 72), badge_label, font=font_badge, fill=accent_hex)

    draw.text((438, 72), "PolySignal", font=font_brand, fill=_MUTED)

    score_text = f"Score {signal.severity}/99"
    draw.rounded_rectangle([width - 250, 62, width - 64, 106], radius=4, fill=_ELEVATED, outline=_BORDER, width=1)
    draw.text((width - 224, 72), score_text, font=font_score, fill=_TEXT)

    # Market question
    wrapped = textwrap.wrap(signal.market_title, width=48)[:3]
    y_cursor = 136
    for line in wrapped:
        draw.text((64, y_cursor), line, font=font_title, fill=_TEXT)
        y_cursor += 48

    # Slim probability bar
    bar_y = 296
    bx1, bx2 = 64, width - 64
    draw.rounded_rectangle([bx1, bar_y, bx2, bar_y + 8], radius=4, fill=_BORDER)
    p = max(0.02, min(0.98, signal.price))
    fill_x = int(bx1 + p * (bx2 - bx1))
    draw.rounded_rectangle([bx1, bar_y, fill_x, bar_y + 8], radius=4, fill=sem_color)

    # 3 Elevated KPI tiles
    box_y1, box_y2 = 332, 448
    action_raw = f"{signal.side} {signal.outcome}"
    action_val = action_raw if len(action_raw) <= 18 else action_raw[:17].rstrip() + "…"
    tiles = [
        (64, 412, "Action", action_val, sem_color),
        (
            428,
            804,
            "Implied Odds",
            f"{signal.price * 100:.1f}c"
            if signal.previous_price is None
            else f"{signal.previous_price * 100:.1f}c -> {signal.price * 100:.1f}c",
            _TEXT,
        ),
        (
            820,
            1136,
            "Position Size" if signal.notional_usdc > 0 else "Trigger",
            f"${signal.notional_usdc:,.0f}" if signal.notional_usdc > 0 else "Orderbook Spike",
            _ACCENT if signal.notional_usdc <= 0 else _TEXT,
        ),
    ]
    for x1, x2, lbl, val, val_col in tiles:
        draw.rounded_rectangle([x1, box_y1, x2, box_y2], radius=6, fill=_ELEVATED, outline=_BORDER, width=1)
        draw.text((x1 + 20, box_y1 + 16), lbl, font=font_stat_lbl, fill=_MUTED)
        draw.text((x1 + 20, box_y1 + 52), val, font=font_stat_val, fill=val_col)

    # Evidence lines
    ry = 474
    for reason in signal.reason_lines[:3]:
        draw.text((66, ry), f"• {reason[:88]}", font=font_reason, fill=_MUTED)
        ry += 34

    # Footer
    ts_str = datetime.fromtimestamp(signal.detected_at, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    id_part = f"#{signal_id}  ·  " if signal_id is not None else ""
    draw.line([64, 594, width - 64, 594], fill=_BORDER, width=1)
    draw.text((64, 608), f"PolySignal (@PolySignL_bot)  ·  {id_part}{ts_str}", font=font_footer, fill=_MUTED)
    wallet_foot = signal.wallet_label if signal.wallet else "Live Polymarket Flow"
    draw.text((width - 360, 608), wallet_foot[:28], font=font_footer, fill=_TEXT)

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()
