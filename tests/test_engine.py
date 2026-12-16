"""Unit tests for signal classification, anti-noise filters, and spike detection."""

from __future__ import annotations

from polysignal.config import Settings
from polysignal.engine.filters import evaluate_trade, is_sports_market
from polysignal.engine.models import MarketInfo, SignalKind, Trade, WalletProfile
from polysignal.engine.spike_detector import OddsSpikeDetector


def _make_trade(
    *,
    price: float = 0.42,
    size: float = 10000.0,
    title: str = "Will Fed cut rates in January?",
    slug: str = "fed-cut-january",
) -> Trade:
    return Trade(
        tx_hash="0xabc123",
        proxy_wallet="0x1111111111111111111111111111111111111111",
        side="BUY",
        token_id="tok_yes",
        condition_id="cond_1",
        size=size,
        price=price,
        timestamp=1_797_440_000,
        title=title,
        slug=slug,
        event_slug=slug,
        outcome="Yes",
        trader_name="InsiderTester",
    )


def test_is_sports_market_detection() -> None:
    assert is_sports_market("GVVV vs. Feyenoord Rotterdam: O/U 4.5", "nlc-gvv-fey-2026-12-16-total-4pt5")
    assert is_sports_market("Counter-Strike: B8 vs Hype Tech - Map 1 Winner", "cs2-b8-ht1-2026-12-16-game1")
    assert not is_sports_market("Xi Jinping out before 2027?", "xi-jinping-out-before-2027")


def test_rejects_99c_sweep_and_1c_dust() -> None:
    settings = Settings()
    now = 1_797_440_100.0
    profile = WalletProfile(
        wallet="0x1111",
        activity_count=1,
        first_seen_ts=int(now - 3600),
        unique_markets=1,
        positions_count=1,
        winning_positions=0,
        total_pnl_usdc=0.0,
        total_cost_usdc=4000.0,
        win_rate=0.0,
        roi_pct=0.0,
        fetched_at=now,
    )
    assert evaluate_trade(_make_trade(price=0.99, size=50000), profile, settings, now_ts=now) is None
    assert evaluate_trade(_make_trade(price=0.01, size=500000), profile, settings, now_ts=now) is None


def test_fresh_insider_trigger() -> None:
    settings = Settings()
    now = 1_797_440_100.0
    profile = WalletProfile(
        wallet="0x1111",
        activity_count=2,
        first_seen_ts=int(now - 4 * 3600),
        unique_markets=1,
        positions_count=1,
        winning_positions=0,
        total_pnl_usdc=0.0,
        total_cost_usdc=4200.0,
        win_rate=0.0,
        roi_pct=0.0,
        fetched_at=now,
    )
    sig = evaluate_trade(_make_trade(price=0.42, size=10000), profile, settings, now_ts=now)
    assert sig is not None
    assert sig.kind == SignalKind.FRESH_INSIDER
    assert 75 <= sig.severity <= 99
    assert not sig.is_sports


def test_smart_wallet_and_whale_triggers() -> None:
    settings = Settings()
    now = 1_797_440_100.0
    smart_profile = WalletProfile(
        wallet="0x2222",
        activity_count=40,
        first_seen_ts=int(now - 400 * 3600),
        unique_markets=15,
        positions_count=10,
        winning_positions=7,
        total_pnl_usdc=18500.0,
        total_cost_usdc=30000.0,
        win_rate=0.70,
        roi_pct=61.6,
        fetched_at=now,
    )
    sig = evaluate_trade(_make_trade(price=0.50, size=6000), smart_profile, settings, now_ts=now)
    assert sig is not None
    assert sig.kind == SignalKind.SMART_WALLET

    avg_profile = WalletProfile(
        wallet="0x3333",
        activity_count=50,
        first_seen_ts=int(now - 400 * 3600),
        unique_markets=20,
        positions_count=10,
        winning_positions=4,
        total_pnl_usdc=-500.0,
        total_cost_usdc=50000.0,
        win_rate=0.40,
        roi_pct=-1.0,
        fetched_at=now,
    )
    whale_sig = evaluate_trade(_make_trade(price=0.50, size=40000), avg_profile, settings, now_ts=now)
    assert whale_sig is not None
    assert whale_sig.kind == SignalKind.CONVICTION_WHALE


def test_odds_spike_detector_and_cooldown() -> None:
    detector = OddsSpikeDetector(window_seconds=60, min_delta=0.05, cooldown_seconds=600)
    market = MarketInfo(
        market_id="1",
        condition_id="cond_spike",
        question="Will BTC hit $120k in December?",
        slug="btc-120k-dec",
        event_slug="btc-120k-dec",
        outcomes=["Yes", "No"],
        outcome_prices=[0.40, 0.60],
        clob_token_ids=["tok1", "tok2"],
        volume_24h=250000.0,
    )
    t0 = 1_797_440_000.0
    assert detector.record_tick("tok1", 0.40, market, "Yes", ts=t0) is None
    assert detector.record_tick("tok1", 0.42, market, "Yes", ts=t0 + 10) is None
    sig = detector.record_tick("tok1", 0.47, market, "Yes", ts=t0 + 25)
    assert sig is not None
    assert sig.kind == SignalKind.ODDS_SPIKE
    assert sig.previous_price == 0.40
    assert sig.price == 0.47
    # Cooldown suppresses immediate second spike
    assert detector.record_tick("tok1", 0.56, market, "Yes", ts=t0 + 35) is None
