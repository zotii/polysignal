"""Tests for SQLite WAL storage and Polygon USDC receipt verification."""

from __future__ import annotations

import httpx
import pytest
import respx

from polysignal.billing.crypto_verify import ERC20_TRANSFER_TOPIC, PolygonUSDCVerifier
from polysignal.engine.models import Signal, SignalKind
from polysignal.storage.db import Database


def _sample_signal(sig_hash: str, detected_at: float, *, is_sports: bool = False) -> Signal:
    return Signal(
        signal_hash=sig_hash,
        kind=SignalKind.FRESH_INSIDER,
        severity=88,
        market_title="Will X happen?",
        market_slug="will-x-happen",
        event_slug="will-x-happen",
        condition_id="0xcond",
        outcome="Yes",
        side="BUY",
        price=0.35,
        previous_price=None,
        notional_usdc=7000.0,
        wallet="0x1234",
        wallet_label="0x1234",
        wallet_age_hours=2.0,
        wallet_markets_count=1,
        wallet_win_rate=None,
        wallet_total_pnl=None,
        tx_hash="0xtx",
        is_sports=is_sports,
        detected_at=detected_at,
        reason_lines=["Wallet age 2.0h", "Concentrated $7,000 BUY"],
    )


async def test_db_dedup_delayed_funnel_and_invoice_activation() -> None:
    db = Database(":memory:")
    await db.init()
    try:
        sig = _sample_signal("hash_1", detected_at=1000.0)
        id1 = await db.save_signal(sig)
        id2 = await db.save_signal(sig)
        assert id1 == 1
        assert id2 is None

        # Pending delayed free channel
        assert await db.get_pending_free_channel_signals(now_ts=1200.0, delay_seconds=300) == []
        pending = await db.get_pending_free_channel_signals(now_ts=1350.0, delay_seconds=300)
        assert len(pending) == 1
        await db.mark_free_delivered(id1)
        assert await db.get_pending_free_channel_signals(now_ts=1400.0, delay_seconds=300) == []

        # Invoice + activation
        await db.create_invoice("inv_1", 777, "pro", 30, 9.0, "0xMerchant")
        exp = await db.complete_invoice_and_activate("inv_1", "0xdeadbeef", now_ts=2000.0)
        assert exp == pytest.approx(2000.0 + 30 * 86400.0)
        assert await db.is_tx_hash_used("0xDEADBEEF")
        pro_users = await db.list_active_pro_users(now_ts=2001.0)
        assert len(pro_users) == 1
        assert pro_users[0]["telegram_id"] == 777
    finally:
        await db.close()


@respx.mock
async def test_polygon_usdc_verifier_cases() -> None:
    merchant = "0x1234567890abcdef1234567890abcdef12345678"
    sender_topic = "0x" + "0" * 24 + "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    merchant_topic = "0x" + "0" * 24 + merchant[2:]
    wrong_topic = "0x" + "0" * 24 + "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    tx_hash = "0x" + "a" * 64
    rpc_url = "https://polygon-bor-rpc.publicnode.com"

    verifier = PolygonUSDCVerifier(rpc_url=rpc_url, recipient_wallet=merchant)

    # 1. Valid 9.00 native USDC transfer
    respx.post(rpc_url).mock(
        return_value=httpx.Response(
            200,
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "result": {
                    "status": "0x1",
                    "logs": [
                        {
                            "address": "0x3c499c542cef5e3811e1192ce70d8cc03d5c3359",
                            "topics": [ERC20_TRANSFER_TOPIC, sender_topic, merchant_topic],
                            "data": hex(9_000_000),
                        }
                    ],
                },
            },
        )
    )
    ok_res = await verifier.verify_tx(tx_hash, expected_usdc=9.0)
    assert ok_res.ok
    assert ok_res.token_symbol == "USDC"
    assert ok_res.amount_usdc == 9.0

    # 2. Insufficient 5.00 USDC.e transfer
    respx.post(rpc_url).mock(
        return_value=httpx.Response(
            200,
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "result": {
                    "status": "0x1",
                    "logs": [
                        {
                            "address": "0x2791bca1f2de4661ed88a30c99a7a9449aa84174",
                            "topics": [ERC20_TRANSFER_TOPIC, sender_topic, merchant_topic],
                            "data": hex(5_000_000),
                        }
                    ],
                },
            },
        )
    )
    low_res = await verifier.verify_tx(tx_hash, expected_usdc=9.0)
    assert not low_res.ok
    assert "Insufficient" in low_res.error

    # 3. Wrong recipient
    respx.post(rpc_url).mock(
        return_value=httpx.Response(
            200,
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "result": {
                    "status": "0x1",
                    "logs": [
                        {
                            "address": "0x3c499c542cef5e3811e1192ce70d8cc03d5c3359",
                            "topics": [ERC20_TRANSFER_TOPIC, sender_topic, wrong_topic],
                            "data": hex(9_000_000),
                        }
                    ],
                },
            },
        )
    )
    wrong_res = await verifier.verify_tx(tx_hash, expected_usdc=9.0)
    assert not wrong_res.ok

    # 4. Failed status 0x0
    respx.post(rpc_url).mock(
        return_value=httpx.Response(
            200,
            json={"jsonrpc": "2.0", "id": 1, "result": {"status": "0x0", "logs": []}},
        )
    )
    fail_res = await verifier.verify_tx(tx_hash, expected_usdc=9.0)
    assert not fail_res.ok
