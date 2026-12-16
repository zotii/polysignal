"""Anti-noise classifiers and 3-trigger trade signal evaluation."""

from __future__ import annotations

import hashlib
import time
from typing import TYPE_CHECKING

from polysignal.engine.models import Signal, SignalKind, Trade, WalletProfile

if TYPE_CHECKING:
    from polysignal.config import Settings

_SPORTS_SLUG_PREFIXES = (
    "nba-",
    "nfl-",
    "nhl-",
    "mlb-",
    "mls-",
    "cs2-",
    "lol-",
    "dota-",
    "val-",
    "ufc-",
    "mma-",
    "atp-",
    "wta-",
    "epl-",
    "ucl-",
    "uel-",
    "spl-",
    "nlc-",
    "laliga-",
    "bundesliga-",
    "seriea-",
    "ligue1-",
    "euroleague-",
    "ncaa-",
    "f1-",
)

_SPORTS_TITLE_TOKENS = (
    " vs. ",
    " vs ",
    "o/u ",
    "over/under",
    "map 1 winner",
    "map 2 winner",
    "map 3 winner",
    "moneyline",
    "spread:",
    "(bo3)",
    "(bo5)",
    " fc win ",
    " united win ",
    " city win ",
    " saudi club win ",
)


def is_sports_market(title: str, slug: str, event_slug: str = "") -> bool:
    """Deterministically classify sports/esports wagering markets."""
    slug_low = (slug or "").strip().lower()
    ev_low = (event_slug or "").strip().lower()
    for prefix in _SPORTS_SLUG_PREFIXES:
        if slug_low.startswith(prefix) or ev_low.startswith(prefix):
            return True

    title_low = (title or "").strip().lower()
    return any(tok in title_low for tok in _SPORTS_TITLE_TOKENS)


def _clamp_score(value: float, low: int = 50, high: int = 99) -> int:
    return max(low, min(high, int(round(value))))


def evaluate_trade(
    trade: Trade,
    profile: WalletProfile,
    settings: Settings,
    now_ts: float | None = None,
) -> Signal | None:
    """Evaluate a large trade + wallet profile into an actionable Signal or None."""
    if trade.price < settings.min_signal_price or trade.price > settings.max_signal_price:
        return None

    now = now_ts if now_ts is not None else time.time()
    notional = trade.notional_usdc
    if notional <= 0:
        return None

    age_hours = (
        max(0.0, (now - profile.first_seen_ts) / 3600.0)
        if profile.first_seen_ts > 0
        else 0.0
    )
    sports = is_sports_market(trade.title, trade.slug, trade.event_slug)
    sig_hash = hashlib.sha256(
        f"trade:{trade.tx_hash}:{trade.token_id}:{trade.side}:{trade.proxy_wallet}".encode()
    ).hexdigest()[:24]

    # 1. Fresh Insider Wallet (highest alpha)
    if (
        notional >= settings.fresh_wallet_min_usdc
        and age_hours <= settings.fresh_wallet_max_age_hours
        and profile.activity_count <= settings.fresh_wallet_max_activities
        and profile.unique_markets <= settings.fresh_wallet_max_markets
    ):
        size_bonus = min(15.0, (notional / max(1.0, settings.fresh_wallet_min_usdc)) * 4.0)
        freshness_bonus = max(0.0, 10.0 * (1.0 - age_hours / max(1.0, settings.fresh_wallet_max_age_hours)))
        severity = _clamp_score(74.0 + size_bonus + freshness_bonus, 75, 99)
        reasons = [
            f"Wallet age {age_hours:.1f}h (<= {settings.fresh_wallet_max_age_hours:.0f}h)",
            f"Only {profile.unique_markets} market(s), {profile.activity_count} actions total",
            f"Concentrated ${notional:,.0f} {trade.side} on {trade.outcome} @ {trade.price * 100:.1f}c",
        ]
        return Signal(
            signal_hash=sig_hash,
            kind=SignalKind.FRESH_INSIDER,
            severity=severity,
            market_title=trade.title,
            market_slug=trade.slug,
            event_slug=trade.event_slug,
            condition_id=trade.condition_id,
            outcome=trade.outcome,
            side=trade.side,
            price=trade.price,
            previous_price=None,
            notional_usdc=notional,
            wallet=trade.proxy_wallet,
            wallet_label=trade.display_trader,
            wallet_age_hours=age_hours,
            wallet_markets_count=profile.unique_markets,
            wallet_win_rate=profile.win_rate if profile.positions_count > 0 else None,
            wallet_total_pnl=profile.total_pnl_usdc if profile.positions_count > 0 else None,
            tx_hash=trade.tx_hash,
            is_sports=sports,
            detected_at=now,
            reason_lines=reasons,
        )

    # 2. Proven Smart Wallet
    if (
        notional >= settings.smart_wallet_min_usdc
        and profile.positions_count >= settings.smart_wallet_min_positions
        and profile.win_rate >= settings.smart_wallet_min_win_rate
        and profile.total_pnl_usdc >= settings.smart_wallet_min_total_pnl_usdc
    ):
        pnl_bonus = min(12.0, profile.total_pnl_usdc / 10000.0)
        wr_bonus = (profile.win_rate - settings.smart_wallet_min_win_rate) * 25.0
        size_bonus = min(8.0, notional / 5000.0)
        severity = _clamp_score(70.0 + pnl_bonus + wr_bonus + size_bonus, 70, 95)
        reasons = [
            f"Proven win rate {profile.win_rate * 100:.0f}% across {profile.positions_count} positions",
            f"Tracked PnL: +${profile.total_pnl_usdc:,.0f} ({profile.roi_pct:+.1f}% ROI)",
            f"Entry: ${notional:,.0f} {trade.side} on {trade.outcome} @ {trade.price * 100:.1f}c",
        ]
        return Signal(
            signal_hash=sig_hash,
            kind=SignalKind.SMART_WALLET,
            severity=severity,
            market_title=trade.title,
            market_slug=trade.slug,
            event_slug=trade.event_slug,
            condition_id=trade.condition_id,
            outcome=trade.outcome,
            side=trade.side,
            price=trade.price,
            previous_price=None,
            notional_usdc=notional,
            wallet=trade.proxy_wallet,
            wallet_label=trade.display_trader,
            wallet_age_hours=age_hours,
            wallet_markets_count=profile.unique_markets,
            wallet_win_rate=profile.win_rate,
            wallet_total_pnl=profile.total_pnl_usdc,
            tx_hash=trade.tx_hash,
            is_sports=sports,
            detected_at=now,
            reason_lines=reasons,
        )

    # 3. Conviction Whale
    if notional >= settings.whale_conviction_min_usdc:
        size_bonus = min(25.0, (notional / max(1.0, settings.whale_conviction_min_usdc)) * 6.0)
        severity = _clamp_score(65.0 + size_bonus, 65, 95)
        reasons = [
            f"Large ${notional:,.0f} {trade.side} fill on {trade.outcome} @ {trade.price * 100:.1f}c",
            f"Wallet history: {profile.positions_count} tracked positions, PnL ${profile.total_pnl_usdc:,.0f}",
        ]
        return Signal(
            signal_hash=sig_hash,
            kind=SignalKind.CONVICTION_WHALE,
            severity=severity,
            market_title=trade.title,
            market_slug=trade.slug,
            event_slug=trade.event_slug,
            condition_id=trade.condition_id,
            outcome=trade.outcome,
            side=trade.side,
            price=trade.price,
            previous_price=None,
            notional_usdc=notional,
            wallet=trade.proxy_wallet,
            wallet_label=trade.display_trader,
            wallet_age_hours=age_hours,
            wallet_markets_count=profile.unique_markets,
            wallet_win_rate=profile.win_rate if profile.positions_count > 0 else None,
            wallet_total_pnl=profile.total_pnl_usdc if profile.positions_count > 0 else None,
            tx_hash=trade.tx_hash,
            is_sports=sports,
            detected_at=now,
            reason_lines=reasons,
        )

    return None
