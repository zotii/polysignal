"""Unit tests for Polymarket Gamma / Data API v2 client and WebSocket parser."""

from __future__ import annotations

import httpx
import respx

from polysignal.polymarket.client import DATA_V2_BASE, GAMMA_BASE, PolymarketClient
from polysignal.polymarket.ws_stream import parse_ws_price_events


@respx.mock
async def test_fetch_top_markets_parses_stringified_lists() -> None:
    respx.get(f"{GAMMA_BASE}/markets").mock(
        return_value=httpx.Response(
            200,
            json=[
                {
                    "id": "559651",
                    "conditionId": "0xcond",
                    "question": "Xi Jinping out before 2027?",
                    "slug": "xi-jinping-out-before-2027",
                    "outcomes": '["Yes", "No"]',
                    "outcomePrices": '["0.25", "0.75"]',
                    "clobTokenIds": '["111", "222"]',
                    "volume24hr": 8471.0,
                    "liquidityNum": 445056.0,
                    "events": [{"slug": "xi-jinping-out-before-2027"}],
                }
            ],
        )
    )
    pm = PolymarketClient()
    try:
        markets = await pm.fetch_top_markets(limit=1)
        assert len(markets) == 1
        assert markets[0].outcomes == ["Yes", "No"]
        assert markets[0].clob_token_ids == ["111", "222"]
        assert markets[0].outcome_prices == [0.25, 0.75]
        assert not markets[0].is_sports
    finally:
        await pm.close()


@respx.mock
async def test_fetch_trades_and_wallet_profile_ttl_cache() -> None:
    respx.get(f"{DATA_V2_BASE}/trades").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [
                    {
                        "proxy_wallet": "0xAaBbCc",
                        "side": "BUY",
                        "token_id": "111",
                        "condition_id": "0xcond",
                        "size": 10000.0,
                        "price": 0.45,
                        "timestamp": 1797442500,
                        "title": "Test Market",
                        "slug": "test-market",
                        "event_slug": "test-market",
                        "outcome": "Yes",
                        "name": "WhaleAlpha",
                        "transaction_hash": "0xtx1",
                    }
                ]
            },
        )
    )
    act_route = respx.get(f"{DATA_V2_BASE}/activity").mock(
        return_value=httpx.Response(
            200,
            json={"data": [{"timestamp": 1797440000, "condition_id": "0xcond"}]},
        )
    )
    pos_route = respx.get(f"{DATA_V2_BASE}/positions").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [
                    {
                        "condition_id": "0xcond",
                        "first_entry_at": 1797440000,
                        "total_pnl": 1200.0,
                        "entry_cost_usdc": 3000.0,
                    }
                ]
            },
        )
    )

    pm = PolymarketClient(profile_ttl_seconds=900)
    try:
        trades = await pm.fetch_large_trades(min_usdc=2500, limit=5)
        assert len(trades) == 1
        assert trades[0].notional_usdc == 4500.0
        assert trades[0].proxy_wallet == "0xaabbcc"

        p1 = await pm.profile_wallet("0xaabbcc", now_ts=1797442550.0)
        p2 = await pm.profile_wallet("0xaabbcc", now_ts=1797442600.0)
        assert p1.win_rate == 1.0
        assert p2.total_pnl_usdc == 1200.0
        assert act_route.call_count == 1
        assert pos_route.call_count == 1
    finally:
        await pm.close()


def test_parse_ws_price_events() -> None:
    raw = """
    [
      {
        "event_type": "price_change",
        "price_changes": [{"asset_id": "tok1", "price": "0.52"}]
      },
      {
        "event_type": "last_trade_price",
        "asset_id": "tok2",
        "price": "0.61"
      }
    ]
    """
    ticks = parse_ws_price_events(raw, now_ts=1000.0)
    assert ticks == [("tok1", 0.52, 1000.0), ("tok2", 0.61, 1000.0)]
    assert parse_ws_price_events("PONG") == []
