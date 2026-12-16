"""Embedded aiohttp.web server powering the Swiss Signal Telegram Mini App."""

from __future__ import annotations

import asyncio
import json
import time
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from aiohttp import web

from polysignal.billing.crypto_verify import PolygonUSDCVerifier
from polysignal.billing.ton_verify import TonPaymentVerifier
from polysignal.cards import render_signal_card
from polysignal.config import Settings
from polysignal.engine.models import Signal
from polysignal.polymarket.client import PolymarketClient
from polysignal.storage.db import Database
from polysignal.webapp.auth import WebAppUser, verify_telegram_init_data

STATIC_DIR = Path(__file__).resolve().parent / "static"


def _extract_slug(raw: str) -> str:
    text = raw.strip()
    if text.startswith(("http://", "https://")):
        parsed = urlparse(text)
        parts = [p for p in parsed.path.split("/") if p]
        if len(parts) >= 2 and parts[0] in ("event", "market"):
            return parts[1]
        return parts[-1] if parts else ""
    return text.strip("/")


def _serialize_signal(
    sig_id: int,
    sig: Signal,
    *,
    is_pro: bool = True,
    live_price: float | None = None,
) -> dict[str, Any]:
    wallet_locked = sig.kind.value == "FRESH_INSIDER" and not is_pro and bool(sig.wallet)
    return {
        "id": sig_id,
        "kind": sig.kind.value,
        "severity": sig.severity,
        "market_title": sig.market_title,
        "market_slug": sig.market_slug,
        "event_slug": sig.event_slug,
        "outcome": sig.outcome,
        "side": sig.side,
        "price": sig.price,
        "current_price": live_price,
        "previous_price": sig.previous_price,
        "notional_usdc": sig.notional_usdc,
        "wallet": "" if wallet_locked else sig.wallet,
        "wallet_label": "PRO LOCKED" if wallet_locked else sig.wallet_label,
        "wallet_locked": wallet_locked,
        "wallet_age_hours": sig.wallet_age_hours,
        "wallet_markets_count": sig.wallet_markets_count,
        "wallet_win_rate": sig.wallet_win_rate,
        "wallet_total_pnl": sig.wallet_total_pnl,
        "is_sports": sig.is_sports,
        "detected_at": sig.detected_at,
        "reason_lines": sig.reason_lines,
        "polymarket_url": sig.polymarket_url,
        "wallet_profile_url": "" if wallet_locked else sig.wallet_profile_url,
    }


def _is_user_pro(user_row: dict[str, Any] | None) -> bool:
    if not user_row:
        return False
    return (
        user_row.get("plan") in ("pro", "server")
        and float(user_row.get("expires_at") or 0) > time.time()
    )


def create_webapp(
    *,
    db: Database,
    pm_client: PolymarketClient,
    verifier: PolygonUSDCVerifier,
    ton_verifier: TonPaymentVerifier,
    settings: Settings,
    get_streams_count: Callable[[], int] | None = None,
    get_live_price: Callable[[str, str, str], float | None] | None = None,
    sse_hub: Any | None = None,
    bot_username: str = "",
) -> web.Application:
    """Build and configure the aiohttp web application."""
    app = web.Application()

    async def _resolve_user(request: web.Request, *, require_write: bool = False) -> WebAppUser | None:
        init_data = request.headers.get("X-Telegram-Init-Data", "")
        if init_data:
            verified = verify_telegram_init_data(init_data, settings.telegram_bot_token)
            if verified:
                await db.upsert_user(verified.telegram_id, verified.username)
                return verified

        is_proxied = bool(
            request.headers.get("CF-Connecting-IP") or request.headers.get("X-Forwarded-For")
        )
        remote = request.remote or ""
        is_local = remote in ("127.0.0.1", "::1", "")
        if settings.webapp_dev_fallback and is_local and not is_proxied:
            owners = sorted(settings.owner_ids_set)
            fallback_id = owners[0] if owners else 1000001
            await db.upsert_user(fallback_id, "local_preview")
            return WebAppUser(telegram_id=fallback_id, username="local_preview")

        if not require_write:
            return WebAppUser(telegram_id=0, username="guest")
        return None

    async def _resolve_pro_flag(user_ident: WebAppUser) -> tuple[dict[str, Any] | None, bool]:
        if user_ident.telegram_id <= 0:
            return None, False
        user_row = await db.upsert_user(user_ident.telegram_id, user_ident.username)
        return user_row, _is_user_pro(user_row)

    async def index(_request: web.Request) -> web.FileResponse:
        return web.FileResponse(STATIC_DIR / "index.html")

    async def landing(_request: web.Request) -> web.FileResponse:
        return web.FileResponse(STATIC_DIR / "landing.html")

    async def health(_request: web.Request) -> web.Response:
        return web.json_response({"ok": True})

    async def overview(request: web.Request) -> web.Response:
        user_ident = await _resolve_user(request)
        if not user_ident:
            return web.json_response({"error": "Unauthorized"}, status=401)

        user_row, is_pro = await _resolve_pro_flag(user_ident)
        metrics = await db.get_overview_metrics()
        streams = get_streams_count() if get_streams_count else 0

        has_ton = len(settings.ton_wallet_address.strip()) >= 20
        has_poly = (
            len(settings.polygon_wallet_address) == 42
            and settings.polygon_wallet_address != "0x" + "0" * 40
        )

        return web.json_response(
            {
                "metrics": metrics,
                "streams_count": streams,
                "bot_username": bot_username or "PolySignL_bot",
                "user": {
                    "telegram_id": user_row["telegram_id"] if user_row else 0,
                    "username": user_row["username"] if user_row else "guest",
                    "plan": user_row["plan"] if user_row else "free",
                    "is_pro": is_pro,
                    "expires_at": user_row["expires_at"] if user_row else 0,
                    "min_usd": user_row["min_usd"] if user_row else 3000,
                    "include_sports": bool(user_row["include_sports"]) if user_row else False,
                    "alerts_enabled": bool(user_row["alerts_enabled"]) if user_row else False,
                    "lang": (user_row.get("lang") or "en") if user_row else "en",
                },
                "wallets": {
                    "ton_configured": has_ton,
                    "ton_address": settings.ton_wallet_address if has_ton else "",
                    "polygon_configured": has_poly,
                    "polygon_address": settings.polygon_wallet_address if has_poly else "",
                },
                "pricing": {
                    "pro_weekly": settings.price_pro_weekly_usdc,
                    "pro_monthly": settings.price_pro_monthly_usdc,
                    "server_monthly": settings.price_server_monthly_usdc,
                },
            }
        )

    async def list_signals(request: web.Request) -> web.Response:
        user_ident = await _resolve_user(request)
        if not user_ident:
            return web.json_response({"error": "Unauthorized"}, status=401)
        _, is_pro = await _resolve_pro_flag(user_ident)

        kind = request.query.get("kind", "ALL").upper()
        side = request.query.get("side", "ALL").upper()
        sports_param = request.query.get("sports", "0")
        include_sports = sports_param in ("1", "true", "yes")
        search = request.query.get("q", "")
        try:
            min_usd = float(request.query.get("min_usd", "0") or 0)
        except ValueError:
            min_usd = 0.0
        try:
            limit = max(1, min(100, int(request.query.get("limit", "40") or 40)))
        except ValueError:
            limit = 40

        rows = await db.query_signals(
            kind=kind,
            side=side,
            include_sports=include_sports,
            search=search,
            min_usd=min_usd,
            limit=limit,
        )
        out = []
        for sig_id, sig in rows:
            live_p = (
                get_live_price(sig.market_slug, sig.event_slug, sig.outcome)
                if get_live_price
                else None
            )
            out.append(_serialize_signal(sig_id, sig, is_pro=is_pro, live_price=live_p))
        return web.json_response({"signals": out})

    async def stream_signals(request: web.Request) -> web.StreamResponse:
        user_ident = await _resolve_user(request)
        if not user_ident:
            return web.json_response({"error": "Unauthorized"}, status=401)
        _, is_pro = await _resolve_pro_flag(user_ident)

        resp = web.StreamResponse(
            status=200,
            reason="OK",
            headers={
                "Content-Type": "text/event-stream",
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )
        await resp.prepare(request)
        if sse_hub is None:
            await resp.write(b": stream-unavailable\n\n")
            return resp

        q = sse_hub.subscribe_sse()
        try:
            await resp.write(b": connected\n\n")
            while True:
                try:
                    sig_id, sig = await asyncio.wait_for(q.get(), timeout=20.0)
                    live_p = (
                        get_live_price(sig.market_slug, sig.event_slug, sig.outcome)
                        if get_live_price
                        else None
                    )
                    payload = json.dumps(
                        _serialize_signal(sig_id, sig, is_pro=is_pro, live_price=live_p)
                    )
                    await resp.write(f"data: {payload}\n\n".encode("utf-8"))
                except asyncio.TimeoutError:
                    await resp.write(b": ping\n\n")
        except (asyncio.CancelledError, ConnectionResetError):
            pass
        finally:
            sse_hub.unsubscribe_sse(q)
        return resp

    async def signal_card_png(request: web.Request) -> web.Response:
        raw_id = request.match_info.get("id", "")
        if not raw_id.isdigit():
            return web.json_response({"error": "Invalid signal id"}, status=400)
        sig_id = int(raw_id)
        sig = await db.get_signal_by_id(sig_id)
        if not sig:
            return web.json_response({"error": "Signal not found"}, status=404)
        png_bytes = render_signal_card(sig, signal_id=sig_id)
        return web.Response(
            body=png_bytes,
            content_type="image/png",
            headers={"Cache-Control": "public, max-age=300"},
        )

    async def update_filters(request: web.Request) -> web.Response:
        user_ident = await _resolve_user(request, require_write=True)
        if not user_ident:
            return web.json_response(
                {"error": "Open inside @PolySignL_bot in Telegram to save settings."}, status=401
            )
        body = await request.json()
        min_usd = body.get("min_usd")
        include_sports = body.get("include_sports")
        alerts_enabled = body.get("alerts_enabled")
        raw_lang = body.get("lang")
        lang_val = str(raw_lang).lower() if raw_lang in ("en", "uk", "ru") else None
        updated = await db.update_user_filters(
            user_ident.telegram_id,
            min_usd=float(min_usd) if min_usd is not None else None,
            include_sports=bool(include_sports) if include_sports is not None else None,
            alerts_enabled=bool(alerts_enabled) if alerts_enabled is not None else None,
            lang=lang_val,
        )
        return web.json_response(
            {
                "min_usd": updated["min_usd"],
                "include_sports": bool(updated["include_sports"]),
                "alerts_enabled": bool(updated["alerts_enabled"]),
                "lang": updated.get("lang") or "en",
            }
        )

    async def get_watchlist(request: web.Request) -> web.Response:
        user_ident = await _resolve_user(request)
        if not user_ident:
            return web.json_response({"error": "Unauthorized"}, status=401)
        if user_ident.telegram_id <= 0:
            return web.json_response({"items": []})
        items = await db.list_watches(user_ident.telegram_id)
        return web.json_response({"items": items})

    async def add_watchlist(request: web.Request) -> web.Response:
        user_ident = await _resolve_user(request, require_write=True)
        if not user_ident:
            return web.json_response(
                {"error": "Open inside @PolySignL_bot in Telegram to use Watchlist."}, status=401
            )
        body = await request.json()
        raw_query = str(body.get("query") or "").strip()
        slug = _extract_slug(raw_query)
        if not slug:
            return web.json_response({"error": "Paste a Polymarket event URL or slug."}, status=400)

        user_row = await db.upsert_user(user_ident.telegram_id)
        watches = await db.list_watches(user_ident.telegram_id)
        is_pro = user_row["plan"] in ("pro", "server") and float(user_row["expires_at"]) > time.time()
        limit = 20 if is_pro else 1
        if len(watches) >= limit and not any(w["slug"] == slug for w in watches):
            return web.json_response(
                {"error": f"Watchlist limit reached ({limit} slot on current plan)."}, status=403
            )

        market = await pm_client.fetch_market_by_slug(slug)
        if not market:
            return web.json_response({"error": "Market not found on Polymarket."}, status=404)

        target_slug = market.event_slug or market.slug
        await db.add_watch(user_ident.telegram_id, target_slug, market.question)
        return web.json_response({"slug": target_slug, "question": market.question})

    async def delete_watchlist(request: web.Request) -> web.Response:
        user_ident = await _resolve_user(request, require_write=True)
        if not user_ident:
            return web.json_response({"error": "Unauthorized"}, status=401)
        slug = request.match_info.get("slug", "").strip()
        removed = await db.remove_watch(user_ident.telegram_id, slug)
        return web.json_response({"removed": removed})

    async def get_wallet_watches(request: web.Request) -> web.Response:
        user_ident = await _resolve_user(request)
        if not user_ident:
            return web.json_response({"error": "Unauthorized"}, status=401)
        if user_ident.telegram_id <= 0:
            return web.json_response({"items": []})
        items = await db.list_wallet_watches(user_ident.telegram_id)
        return web.json_response({"items": items})

    async def add_wallet_watch(request: web.Request) -> web.Response:
        user_ident = await _resolve_user(request, require_write=True)
        if not user_ident:
            return web.json_response(
                {"error": "Open inside @PolySignL_bot in Telegram to follow wallets."}, status=401
            )
        body = await request.json()
        wallet = str(body.get("wallet") or "").strip().lower()
        label = str(body.get("label") or "").strip() or (
            f"{wallet[:6]}...{wallet[-4:]}" if len(wallet) >= 12 else wallet
        )
        if not wallet.startswith("0x") or len(wallet) < 10:
            return web.json_response({"error": "Invalid wallet address."}, status=400)

        user_row, is_pro = await _resolve_pro_flag(user_ident)
        watches = await db.list_wallet_watches(user_ident.telegram_id)
        limit = 20 if is_pro else 1
        if len(watches) >= limit and not any(w["wallet"] == wallet for w in watches):
            return web.json_response(
                {"error": f"Wallet watch limit reached ({limit} slot on current plan)."}, status=403
            )
        await db.add_wallet_watch(user_ident.telegram_id, wallet, label)
        return web.json_response({"wallet": wallet, "label": label})

    async def delete_wallet_watch(request: web.Request) -> web.Response:
        user_ident = await _resolve_user(request, require_write=True)
        if not user_ident:
            return web.json_response({"error": "Unauthorized"}, status=401)
        wallet = request.match_info.get("wallet", "").strip().lower()
        removed = await db.remove_wallet_watch(user_ident.telegram_id, wallet)
        return web.json_response({"removed": removed})

    async def create_invoice(request: web.Request) -> web.Response:
        user_ident = await _resolve_user(request, require_write=True)
        if not user_ident:
            return web.json_response(
                {"error": "Open inside @PolySignL_bot in Telegram to upgrade."}, status=401
            )
        body = await request.json()
        tier = str(body.get("tier") or "")
        plan_map = {
            "pro_monthly": ("pro", 30, settings.price_pro_monthly_usdc),
            "pro_weekly": ("pro", 7, settings.price_pro_weekly_usdc),
            "server_monthly": ("server", 30, settings.price_server_monthly_usdc),
        }
        if tier not in plan_map:
            return web.json_response({"error": "Unknown plan tier."}, status=400)

        plan, days, amount = plan_map[tier]
        inv_id = uuid.uuid4().hex[:12]
        memo = f"PS-{inv_id[:8].upper()}"
        has_ton = len(settings.ton_wallet_address.strip()) >= 20
        primary_addr = settings.ton_wallet_address if has_ton else settings.polygon_wallet_address
        await db.create_invoice(
            invoice_id=inv_id,
            telegram_id=user_ident.telegram_id,
            plan=plan,
            duration_days=days,
            amount_usdc=amount,
            wallet_address=primary_addr,
        )
        return web.json_response(
            {
                "invoice_id": inv_id,
                "plan": plan,
                "duration_days": days,
                "amount_usdc": amount,
                "memo": memo,
                "ton_address": settings.ton_wallet_address if has_ton else "",
                "polygon_address": (
                    settings.polygon_wallet_address
                    if settings.polygon_wallet_address != "0x" + "0" * 40
                    else ""
                ),
            }
        )

    async def verify_invoice(request: web.Request) -> web.Response:
        user_ident = await _resolve_user(request, require_write=True)
        if not user_ident:
            return web.json_response({"error": "Unauthorized"}, status=401)
        inv_id = request.match_info.get("invoice_id", "").strip()
        inv = await db.get_latest_pending_invoice(user_ident.telegram_id)
        if not inv or str(inv["invoice_id"]) != inv_id:
            return web.json_response({"error": "Pending invoice not found."}, status=404)

        body = await request.json()
        method = str(body.get("method") or "ton").lower()
        if method == "ton":
            memo = f"PS-{inv_id[:8].upper()}"
            res = await ton_verifier.verify_invoice_memo(memo, float(inv["amount_usdc"]))
            if not res.ok:
                return web.json_response({"error": res.error}, status=400)
            if await db.is_tx_hash_used(res.tx_id):
                return web.json_response({"error": "Transaction already redeemed."}, status=409)
            exp = await db.complete_invoice_and_activate(inv_id, res.tx_id)
            return web.json_response(
                {"ok": True, "plan": inv["plan"], "expires_at": exp, "asset": res.asset_symbol}
            )

        tx_hash = str(body.get("tx_hash") or "").strip()
        if await db.is_tx_hash_used(tx_hash):
            return web.json_response({"error": "Transaction already redeemed."}, status=409)
        poly_res = await verifier.verify_tx(tx_hash, float(inv["amount_usdc"]))
        if not poly_res.ok:
            return web.json_response({"error": poly_res.error}, status=400)
        exp = await db.complete_invoice_and_activate(inv_id, tx_hash)
        return web.json_response(
            {"ok": True, "plan": inv["plan"], "expires_at": exp, "asset": poly_res.token_symbol}
        )

    app.router.add_get("/", index)
    app.router.add_get("/app", index)
    app.router.add_get("/landing", landing)
    app.router.add_get("/health", health)
    app.router.add_static("/static", STATIC_DIR)
    app.router.add_get("/api/overview", overview)
    app.router.add_get("/api/signals", list_signals)
    app.router.add_get("/api/stream", stream_signals)
    app.router.add_get("/api/signals/{id}/card.png", signal_card_png)
    app.router.add_post("/api/filters", update_filters)
    app.router.add_get("/api/watchlist", get_watchlist)
    app.router.add_post("/api/watchlist", add_watchlist)
    app.router.add_delete("/api/watchlist/{slug}", delete_watchlist)
    app.router.add_get("/api/wallet-watches", get_wallet_watches)
    app.router.add_post("/api/wallet-watches", add_wallet_watch)
    app.router.add_delete("/api/wallet-watches/{wallet}", delete_wallet_watch)
    app.router.add_post("/api/invoices", create_invoice)
    app.router.add_post("/api/invoices/{invoice_id}/verify", verify_invoice)
    return app
