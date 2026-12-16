"""Core domain dataclasses for PolySignal."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class SignalKind(str, Enum):
    """Supported high-signal alert categories."""

    FRESH_INSIDER = "FRESH_INSIDER"
    SMART_WALLET = "SMART_WALLET"
    CONVICTION_WHALE = "CONVICTION_WHALE"
    ODDS_SPIKE = "ODDS_SPIKE"


@dataclass(slots=True)
class MarketInfo:
    """Normalized Polymarket market metadata."""

    market_id: str
    condition_id: str
    question: str
    slug: str
    event_slug: str
    outcomes: list[str]
    outcome_prices: list[float]
    clob_token_ids: list[str]
    volume_24h: float = 0.0
    liquidity: float = 0.0
    active: bool = True
    closed: bool = False
    is_sports: bool = False

    @property
    def url(self) -> str:
        target = self.event_slug or self.slug
        return f"https://polymarket.com/event/{target}" if target else "https://polymarket.com"


@dataclass(slots=True)
class Trade:
    """Single executed fill from Polymarket Data API v2."""

    tx_hash: str
    proxy_wallet: str
    side: str
    token_id: str
    condition_id: str
    size: float
    price: float
    timestamp: int
    title: str
    slug: str
    event_slug: str
    outcome: str
    trader_name: str = ""
    pseudonym: str = ""

    @property
    def notional_usdc(self) -> float:
        return self.size * self.price

    @property
    def display_trader(self) -> str:
        if self.trader_name:
            return self.trader_name
        if self.pseudonym:
            return self.pseudonym
        if len(self.proxy_wallet) >= 10:
            return f"{self.proxy_wallet[:6]}...{self.proxy_wallet[-4:]}"
        return self.proxy_wallet or "unknown"


@dataclass(slots=True)
class WalletProfile:
    """Aggregated on-chain / Data API v2 wallet profile."""

    wallet: str
    activity_count: int
    first_seen_ts: int
    unique_markets: int
    positions_count: int
    winning_positions: int
    total_pnl_usdc: float
    total_cost_usdc: float
    win_rate: float
    roi_pct: float
    fetched_at: float


@dataclass(slots=True)
class Signal:
    """Detected actionable alert ready for storage, cards, and delivery."""

    signal_hash: str
    kind: SignalKind
    severity: int
    market_title: str
    market_slug: str
    event_slug: str
    condition_id: str
    outcome: str
    side: str
    price: float
    previous_price: float | None
    notional_usdc: float
    wallet: str
    wallet_label: str
    wallet_age_hours: float | None
    wallet_markets_count: int | None
    wallet_win_rate: float | None
    wallet_total_pnl: float | None
    tx_hash: str
    is_sports: bool
    detected_at: float
    reason_lines: list[str] = field(default_factory=list)

    @property
    def polymarket_url(self) -> str:
        target = self.event_slug or self.market_slug
        return f"https://polymarket.com/event/{target}" if target else "https://polymarket.com"

    @property
    def wallet_profile_url(self) -> str:
        if not self.wallet:
            return ""
        return f"https://polymarket.com/profile/{self.wallet}"
