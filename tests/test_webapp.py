"""Tests for Telegram WebApp HMAC auth and aiohttp Mini App endpoints."""

from __future__ import annotations

import hashlib
import hmac
import json
from urllib.parse import urlencode

from aiohttp.test_utils import TestClient, TestServer

from polysignal.billing.crypto_verify import PolygonUSDCVerifier
from polysignal.billing.ton_verify import TonPaymentVerifier
from polysignal.config import Settings
from polysignal.engine.models import Signal, SignalKind
from polysignal.polymarket.client import PolymarketClient
from polysignal.storage.db import Database
from polysignal.webapp.auth import verify_telegram_init_data
from polysignal.webapp.server import create_webapp


def _sign_init_data(user_obj: dict, bot_token: str) -> str:
    pairs = {
        "auth_date": "1797443000",
        "query_id": "AAEAAAE",
        "user": json.dumps(user_obj, separators=(",", ":")),
    }
    check_str = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    sig = hmac.new(secret, check_str.encode("utf-8"), hashlib.sha256).hexdigest()
    pairs["hash"] = sig
    return urlencode(pairs)


def test_verify_telegram_init_data() -> None:
    token = "999999:TEST_TOKEN"
    init_str = _sign_init_data({"id": 7808795546, "username": "zotii"}, token)
    user = verify_telegram_init_data(init_str, token)
    assert user is not None
    assert user.telegram_id == 7808795546
    assert user.username == "zotii"

    tampered = init_str.replace("zotii", "hacker")
    assert verify_telegram_init_data(tampered, token) is None


async def test_webapp_api_endpoints() -> None:
    db = Database(":memory:")
    await db.init()
    pm = PolymarketClient()
    settings = Settings(
        telegram_bot_token="999999:TEST_TOKEN",
        owner_telegram_ids="7808795546",
        ton_wallet_address="UQD_example_non_custodial_ton_space_wallet_address_1234",
        webapp_dev_fallback=True,
    )
    sig = Signal(
        signal_hash="webapp_sig_1",
        kind=SignalKind.FRESH_INSIDER,
        severity=91,
        market_title="Will BTC close above $120k?",
        market_slug="btc-120k",
        event_slug="btc-120k",
        condition_id="0xcond",
        outcome="Yes",
        side="BUY",
        price=0.33,
        previous_price=None,
        notional_usdc=12000.0,
        wallet="0x1111111111111111111111111111111111111111",
        wallet_label="0x1111...1111",
        wallet_age_hours=2.5,
        wallet_markets_count=1,
        wallet_win_rate=None,
        wallet_total_pnl=None,
        tx_hash="0xtx",
        is_sports=False,
        detected_at=1_797_443_000.0,
        reason_lines=["Wallet age 2.5h", "Concentrated $12,000 BUY"],
    )
    sig_id = await db.save_signal(sig)
    assert sig_id == 1

    app = create_webapp(
        db=db,
        pm_client=pm,
        verifier=PolygonUSDCVerifier(settings.polygon_rpc_url, settings.polygon_wallet_address),
        ton_verifier=TonPaymentVerifier(settings.ton_wallet_address),
        settings=settings,
        get_streams_count=lambda: 120,
    )

    try:
        async with TestClient(TestServer(app)) as client:
            r_home = await client.get("/")
            assert r_home.status == 200
            html_body = await r_home.text()
            assert "PolySignal" in html_body

            r_app = await client.get("/app")
            assert r_app.status == 200

            r_landing = await client.get("/landing")
            assert r_landing.status == 200
            assert "gsap" in (await r_landing.text()).lower()

            r_health = await client.get("/health")
            assert r_health.status == 200
            assert (await r_health.json()) == {"ok": True}

            r_ov = await client.get("/api/overview")
            assert r_ov.status == 200
            ov = await r_ov.json()
            assert ov["streams_count"] == 120
            assert ov["wallets"]["ton_configured"] is True

            r_sig = await client.get("/api/signals?kind=ALL&sports=0")
            assert r_sig.status == 200
            sigs = await r_sig.json()
            assert len(sigs["signals"]) == 1
            assert sigs["signals"][0]["market_title"] == "Will BTC close above $120k?"
            # Free tier locks FRESH_INSIDER wallet address
            assert sigs["signals"][0]["wallet_locked"] is True
            assert sigs["signals"][0]["wallet"] == ""

            # Filter by side=BUY&min_usd=5000
            r_buy = await client.get("/api/signals?side=BUY&min_usd=5000")
            assert r_buy.status == 200
            assert len((await r_buy.json())["signals"]) == 1
            r_sell = await client.get("/api/signals?side=SELL")
            assert r_sell.status == 200
            assert len((await r_sell.json())["signals"]) == 0

            # Wallet-watch CRUD + free-tier 1-slot limit
            w1 = await client.post(
                "/api/wallet-watches",
                json={"wallet": "0x1111111111111111111111111111111111111111", "label": "0x1111...1111"},
            )
            assert w1.status == 200
            w2 = await client.post(
                "/api/wallet-watches",
                json={"wallet": "0x2222222222222222222222222222222222222222", "label": "0x2222...2222"},
            )
            assert w2.status == 403
            wl = await client.get("/api/wallet-watches")
            assert len((await wl.json())["items"]) == 1
            wdel = await client.delete("/api/wallet-watches/0x1111111111111111111111111111111111111111")
            assert wdel.status == 200

            # Grant Pro -> FRESH_INSIDER wallet unlocks
            await db.grant_plan(7808795546, "pro", 30)
            r_sig_pro = await client.get("/api/signals?kind=ALL&sports=0")
            assert r_sig_pro.status == 200
            pro_sig = (await r_sig_pro.json())["signals"][0]
            assert pro_sig["wallet_locked"] is False
            assert pro_sig["wallet"] == "0x1111111111111111111111111111111111111111"

            r_card = await client.get("/api/signals/1/card.png")
            assert r_card.status == 200
            png = await r_card.read()
            assert png.startswith(b"\x89PNG\r\n\x1a\n")

            r_flt = await client.post(
                "/api/filters", json={"min_usd": 5000, "include_sports": True, "lang": "uk"}
            )
            assert r_flt.status == 200
            flt = await r_flt.json()
            assert flt["min_usd"] == 5000.0
            assert flt["include_sports"] is True
            assert flt["lang"] == "uk"

            r_ov2 = await client.get("/api/overview")
            assert r_ov2.status == 200
            ov2 = await r_ov2.json()
            assert ov2["user"]["lang"] == "uk"

            r_inv = await client.post("/api/invoices", json={"tier": "pro_monthly"})
            assert r_inv.status == 200
            inv = await r_inv.json()
            assert inv["amount_usdc"] == 9.0
            assert inv["memo"].startswith("PS-")
    finally:
        await pm.close()
        await db.close()
