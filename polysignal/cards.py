"""Viral 1200x675 Hardware-Grade Swiss Signal PNG receipt cards for X, TikTok, and Telegram."""

from __future__ import annotations

import io
import textwrap
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from polysignal.engine.models import Signal, SignalKind

_ACCENT = "#D93814"
_BG = "#E6E3DC"
_OLED = "#141517"
_OLED_INK = "#F5F4F0"
_OLED_MUTED = "#9CA3AF"
_SURFACE = "#FFFFFF"
_INK = "#141414"
_MUTED = "#404040"
_RULE_SOFT = "#CFCAC0"

_BADGE_LABELS: dict[SignalKind, str] = {
    SignalKind.FRESH_INSIDER: "FRESH INSIDER WALLET",
    SignalKind.SMART_WALLET: "PROVEN SMART WALLET",
    SignalKind.CONVICTION_WHALE: "WHALE CONVICTION",
    SignalKind.ODDS_SPIKE: "ODDS VELOCITY SPIKE",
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
    """Render a crisp 1200x675 Hardware-Grade Swiss Signal PNG receipt card."""
    width, height = 1200, 675
    img = Image.new("RGB", (width, height), _BG)
    draw = ImageDraw.Draw(img)

    # Outer Swiss instrument sheet with hard 2px border
    draw.rectangle([32, 32, width - 32, height - 32], fill=_SURFACE, outline=_INK, width=2)
    # Top recessed dark OLED telemetry band
    draw.rectangle([32, 32, width - 32, 118], fill=_OLED, outline=_INK, width=2)
    draw.rectangle([32, 32, width - 32, 38], fill=_ACCENT)

    font_brand = _load_font(20, bold=True)
    font_badge = _load_font(20, bold=True)
    font_score = _load_font(22, bold=True)
    font_title = _load_font(38, bold=True)
    font_stat_lbl = _load_font(17, bold=True)
    font_stat_val = _load_font(32, bold=True)
    font_reason = _load_font(22, bold=False)
    font_footer = _load_font(19, bold=False)

    is_accent = signal.kind in (SignalKind.FRESH_INSIDER, SignalKind.ODDS_SPIKE)
    badge_label = _BADGE_LABELS.get(signal.kind, signal.kind.value)
    badge_fill = _ACCENT if is_accent else "#2A2D32"
    draw.rectangle([64, 54, 410, 100], fill=badge_fill)
    draw.text((82, 65), badge_label, font=font_badge, fill=_OLED_INK)

    draw.text((435, 65), "POLYSIGNAL TERMINAL", font=font_brand, fill=_OLED_MUTED)
    score_text = f"SCORE {signal.severity}/99"
    draw.rectangle([width - 260, 54, width - 64, 100], fill="#1D2024", outline="#2A2D32", width=1)
    draw.text((width - 236, 65), score_text, font=font_score, fill=_OLED_INK)

    # Market question
    wrapped = textwrap.wrap(signal.market_title, width=48)[:3]
    y_cursor = 148
    for line in wrapped:
        draw.text((68, y_cursor), line, font=font_title, fill=_INK)
        y_cursor += 48

    # Calibrated Probability Ruler (0c -> 100c)
    ruler_y = 304
    rx1, rx2 = 120, width - 130
    draw.text((68, ruler_y - 7), "0c", font=font_stat_lbl, fill=_MUTED)
    draw.text((rx2 + 16, ruler_y - 7), "100c", font=font_stat_lbl, fill=_MUTED)
    draw.rectangle([rx1, ruler_y, rx2, ruler_y + 10], fill=_BG, outline=_RULE_SOFT, width=1)
    mid_x = (rx1 + rx2) // 2
    draw.line([mid_x, ruler_y - 4, mid_x, ruler_y + 14], fill=_MUTED, width=2)
    p = max(0.01, min(0.99, signal.price))
    px = int(rx1 + p * (rx2 - rx1))
    if signal.previous_price is not None:
        p0 = max(0.01, min(0.99, signal.previous_price))
        px0 = int(rx1 + p0 * (rx2 - rx1))
        draw.rectangle([min(px0, px), ruler_y + 2, max(px0, px), ruler_y + 8], fill=_ACCENT)
    draw.rectangle([px - 4, ruler_y - 6, px + 4, ruler_y + 16], fill=_ACCENT if is_accent else _INK)

    # 3-Column KPI Grid
    box_y1, box_y2 = 342, 456
    draw.rectangle([68, box_y1, width - 68, box_y2], fill="#F2EFE9", outline=_INK, width=2)
    c1 = 415
    c2 = 815
    draw.line([c1, box_y1, c1, box_y2], fill=_INK, width=2)
    draw.line([c2, box_y1, c2, box_y2], fill=_INK, width=2)

    odds_val = (
        f"{signal.price * 100:.1f}c"
        if signal.previous_price is None
        else f"{signal.previous_price * 100:.1f}c -> {signal.price * 100:.1f}c"
    )
    size_val = f"${signal.notional_usdc:,.0f}" if signal.notional_usdc > 0 else "SPIKE"

    draw.text((88, box_y1 + 16), "DIRECTION & OUTCOME", font=font_stat_lbl, fill=_MUTED)
    draw.text((88, box_y1 + 52), f"{signal.side} {signal.outcome}"[:18], font=font_stat_val, fill=_INK)

    draw.text((c1 + 22, box_y1 + 16), "IMPLIED ODDS", font=font_stat_lbl, fill=_MUTED)
    draw.text((c1 + 22, box_y1 + 52), odds_val, font=font_stat_val, fill=_ACCENT if is_accent else _INK)

    draw.text((c2 + 22, box_y1 + 16), "POSITION SIZE", font=font_stat_lbl, fill=_MUTED)
    draw.text((c2 + 22, box_y1 + 52), size_val, font=font_stat_val, fill=_INK)

    # Evidence lines
    ry = 480
    for reason in signal.reason_lines[:3]:
        draw.text((70, ry), f"> {reason[:88]}", font=font_reason, fill=_INK)
        ry += 34

    # Footer
    ts_str = datetime.fromtimestamp(signal.detected_at, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    id_part = f"#{signal_id}  |  " if signal_id is not None else ""
    draw.line([68, 594, width - 68, 594], fill=_INK, width=1)
    draw.text((68, 608), f"POLYSIGNAL  •  {id_part}{ts_str}", font=font_footer, fill=_MUTED)
    wallet_foot = signal.wallet_label if signal.wallet else "LIVE POLYMARKET EDGE"
    draw.text((width - 410, 608), wallet_foot[:36], font=font_footer, fill=_INK)

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()
