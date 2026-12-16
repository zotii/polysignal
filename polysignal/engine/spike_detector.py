"""Rolling-window odds spike detector fed by the Polymarket CLOB WebSocket."""

from __future__ import annotations

import hashlib
import time
from collections import deque

from polysignal.engine.models import MarketInfo, Signal, SignalKind


class OddsSpikeDetector:
    """Detects sudden probability jumps within a sliding time window."""

    def __init__(
        self,
        window_seconds: int = 60,
        min_delta: float = 0.05,
        cooldown_seconds: int = 600,
        min_price: float = 0.04,
        max_price: float = 0.92,
    ) -> None:
        self.window_seconds = max(5, window_seconds)
        self.min_delta = min_delta
        self.cooldown_seconds = max(10, cooldown_seconds)
        self.min_price = min_price
        self.max_price = max_price
        self._history: dict[str, deque[tuple[float, float]]] = {}
        self._last_alert_ts: dict[str, float] = {}

    def record_tick(
        self,
        token_id: str,
        price: float,
        market: MarketInfo,
        outcome: str,
        ts: float | None = None,
    ) -> Signal | None:
        """Record a live tick and emit an ODDS_SPIKE Signal if threshold & cooldown pass."""
        if price <= 0.0 or price >= 1.0:
            return None

        now = ts if ts is not None else time.time()
        buf = self._history.setdefault(token_id, deque())
        buf.append((now, price))

        cutoff = now - self.window_seconds
        while buf and buf[0][0] < cutoff:
            buf.popleft()

        if len(buf) < 2:
            return None

        oldest_ts, oldest_price = buf[0]
        if price < 0.02 or price > 0.98 or oldest_price < 0.02 or oldest_price > 0.98:
            return None
        if not (
            self.min_price <= price <= self.max_price
            or self.min_price <= oldest_price <= self.max_price
        ):
            return None

        delta = price - oldest_price
        if abs(delta) < self.min_delta:
            return None

        last_ts = self._last_alert_ts.get(market.condition_id, 0.0)
        if now - last_ts < self.cooldown_seconds:
            return None

        self._last_alert_ts[market.condition_id] = now
        elapsed = max(1, int(round(now - oldest_ts)))
        bucket = int(now // self.cooldown_seconds)
        sig_hash = hashlib.sha256(
            f"spike:{market.condition_id}:{bucket}".encode()
        ).hexdigest()[:24]

        direction = "SURGE" if delta > 0 else "DROP"
        severity = min(96, max(70, int(round(68 + abs(delta) * 140))))
        reasons = [
            f"Rapid {direction}: {oldest_price * 100:.1f}c -> {price * 100:.1f}c ({delta * 100:+.1f}c in {elapsed}s)",
            f"Outcome: {outcome} | 24h Vol: ${market.volume_24h:,.0f}",
        ]
        return Signal(
            signal_hash=sig_hash,
            kind=SignalKind.ODDS_SPIKE,
            severity=severity,
            market_title=market.question,
            market_slug=market.slug,
            event_slug=market.event_slug,
            condition_id=market.condition_id,
            outcome=outcome,
            side="BUY" if delta > 0 else "SELL",
            price=price,
            previous_price=oldest_price,
            notional_usdc=0.0,
            wallet="",
            wallet_label="Orderbook Velocity",
            wallet_age_hours=None,
            wallet_markets_count=None,
            wallet_win_rate=None,
            wallet_total_pnl=None,
            tx_hash="",
            is_sports=market.is_sports,
            detected_at=now,
            reason_lines=reasons,
        )
