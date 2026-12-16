"""Viral 1200x675 dark-terminal PNG receipt cards for X, TikTok, and Telegram."""

from __future__ import annotations

import io
import textwrap
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from polysignal.engine.models import Signal, SignalKind

_ACCENT_MAP: dict[SignalKind, tuple[str, str]] = {
    SignalKind.FRESH_INSIDER: ("#F59E0B", "FRESH INSIDER WALLET"),
    SignalKind.SMART_WALLET: ("#10B981", "PROVEN SMART WALLET"),
    SignalKind.CONVICTION_WHALE: ("#A78BFA", "CONVICTION WHALE"),
    SignalKind.ODDS_SPIKE: ("#38BDF8", "ODDS VELOCITY SPIKE"),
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
    """Render a crisp 1200x675 PNG signal card and return raw PNG bytes."""
    width, height = 1200, 675
    img = Image.new("RGB", (width, height), "#0B0F17")
    draw = ImageDraw.Draw(img)

    accent_hex, badge_label = _ACCENT_MAP.get(signal.kind, ("#38BDF8", signal.kind.value))

    # Main outer panel
    draw.rounded_rectangle([36, 36, width - 36, height - 36], radius=24, fill="#131A26", outline="#243044", width=2)
    # Top accent bar
    draw.rounded_rectangle([36, 36, width - 36, 48], radius=6, fill=accent_hex)

    font_badge = _load_font(24, bold=True)
    font_score = _load_font(26, bold=True)
    font_title = _load_font(40, bold=True)
    font_stat_lbl = _load_font(20, bold=False)
    font_stat_val = _load_font(34, bold=True)
    font_reason = _load_font(24, bold=False)
    font_footer = _load_font(20, bold=False)

    # Badge pill
    draw.rounded_rectangle([72, 76, 430, 124], radius=12, fill="#1D2738", outline=accent_hex, width=2)
    draw.text((92, 87), badge_label, font=font_badge, fill=accent_hex)

    # Score pill
    score_text = f"SCORE {signal.severity}/99"
    draw.rounded_rectangle([width - 270, 76, width - 72, 124], radius=12, fill="#1D2738", outline="#334155", width=2)
    draw.text((width - 245, 86), score_text, font=font_score, fill="#F8FAFC")

    # Market question (wrapped cleanly)
    wrapped = textwrap.wrap(signal.market_title, width=46)[:3]
    y_cursor = 152
    for line in wrapped:
        draw.text((72, y_cursor), line, font=font_title, fill="#F8FAFC")
        y_cursor += 50

    # 3 KPI stat boxes
    box_y1 = 325
    box_y2 = 445
    boxes = [
        (72, 415, "DIRECTION & OUTCOME", f"{signal.side} {signal.outcome}"[:20], accent_hex),
        (
            435,
            775,
            "IMPLIED ODDS" if signal.previous_price is None else "ODDS MOVE",
            f"{signal.price * 100:.1f}c"
            if signal.previous_price is None
            else f"{signal.previous_price * 100:.1f}c -> {signal.price * 100:.1f}c",
            "#F8FAFC",
        ),
        (
            795,
            1128,
            "POSITION SIZE" if signal.notional_usdc > 0 else "TRIGGER",
            f"${signal.notional_usdc:,.0f}" if signal.notional_usdc > 0 else "ORDERBOOK SPIKE",
            "#10B981" if signal.notional_usdc > 0 else "#38BDF8",
        ),
    ]
    for x1, x2, lbl, val, val_color in boxes:
        draw.rounded_rectangle([x1, box_y1, x2, box_y2], radius=16, fill="#0E1420", outline="#243044", width=2)
        draw.text((x1 + 20, box_y1 + 18), lbl, font=font_stat_lbl, fill="#94A3B8")
        draw.text((x1 + 20, box_y1 + 54), val, font=font_stat_val, fill=val_color)

    # Reason / Evidence lines
    ry = 472
    for reason in signal.reason_lines[:3]:
        draw.text((76, ry), f"> {reason[:88]}", font=font_reason, fill="#CBD5E1")
        ry += 34

    # Footer
    ts_str = datetime.fromtimestamp(signal.detected_at, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    id_part = f"#{signal_id}  |  " if signal_id is not None else ""
    draw.line([72, 594, width - 72, 594], fill="#243044", width=2)
    draw.text((72, 608), f"PolySignal  •  {id_part}{ts_str}", font=font_footer, fill="#64748B")
    wallet_foot = signal.wallet_label if signal.wallet else "Live Polymarket Edge"
    draw.text((width - 420, 608), wallet_foot[:36], font=font_footer, fill="#94A3B8")

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()
