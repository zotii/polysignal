"""Async runtime orchestrator connecting Polymarket feeds, SQLite, Telegram, and Discord."""

from __future__ import annotations

import asyncio
import logging
import os
import time

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.types import MenuButtonWebApp, WebAppInfo
from aiohttp import web

from polysignal.billing.crypto_verify import PolygonUSDCVerifier
from polysignal.billing.ton_verify import TonPaymentVerifier
from polysignal.bot.formatters import build_signal_keyboard, format_signal_html
from polysignal.bot.handlers import build_router
from polysignal.config import Settings
from polysignal.discord_sink import DiscordWebhookSink
from polysignal.engine.filters import evaluate_trade
from polysignal.engine.models import MarketInfo, Signal
from polysignal.engine.spike_detector import OddsSpikeDetector
from polysignal.polymarket.client import PolymarketClient
from polysignal.polymarket.ws_stream import ClobWebSocketStream
from polysignal.storage.db import Database
from polysignal.webapp.server import create_webapp

logger = logging.getLogger(__name__)


class PolySignalRunner:
    """Runs polling, WebSocket spike detection, delayed funnel, and Telegram bot concurrently."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.db = Database(settings.db_path)
        self.pm = PolymarketClient()
        self.discord = DiscordWebhookSink()
        self.verifier = PolygonUSDCVerifier(
            rpc_url=settings.polygon_rpc_url,
            recipient_wallet=settings.polygon_wallet_address,
        )
        self.ton_verifier = TonPaymentVerifier(
            recipient_wallet=settings.ton_wallet_address,
            tonapi_base_url=settings.tonapi_base_url,
        )
        self.spike_detector = OddsSpikeDetector(
            window_seconds=settings.spike_window_seconds,
            min_delta=settings.spike_min_delta,
            cooldown_seconds=settings.spike_cooldown_seconds,
            min_price=settings.min_signal_price,
            max_price=settings.max_signal_price,
        )
        self.bot: Bot | None = None
        self.bot_username = ""
        self._token_market_map: dict[str, tuple[MarketInfo, str]] = {}
        self._latest_prices: dict[str, float] = {}
        self._sse_subscribers: set[asyncio.Queue[tuple[int, Signal]]] = set()
        self._stop_event = asyncio.Event()

    def _get_ws_tokens(self) -> list[str]:
        return list(self._token_market_map.keys())

    def subscribe_sse(self) -> asyncio.Queue[tuple[int, Signal]]:
        q: asyncio.Queue[tuple[int, Signal]] = asyncio.Queue(maxsize=64)
        self._sse_subscribers.add(q)
        return q

    def unsubscribe_sse(self, q: asyncio.Queue[tuple[int, Signal]]) -> None:
        self._sse_subscribers.discard(q)

    def _broadcast_sse(self, signal_id: int, signal: Signal) -> None:
        for q in list(self._sse_subscribers):
            if q.full():
                try:
                    q.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            try:
                q.put_nowait((signal_id, signal))
            except asyncio.QueueFull:
                pass

    def _record_price(self, market_slug: str, event_slug: str, outcome: str, price: float) -> None:
        out_norm = (outcome or "").strip().lower()
        if not out_norm or not (0.0 < price < 1.0):
            return
        if market_slug:
            self._latest_prices[f"{market_slug.strip().lower()}|{out_norm}"] = price
        if event_slug:
            self._latest_prices[f"{event_slug.strip().lower()}|{out_norm}"] = price

    def get_live_price(self, market_slug: str, event_slug: str, outcome: str) -> float | None:
        out_norm = (outcome or "").strip().lower()
        if not out_norm:
            return None
        if market_slug:
            val = self._latest_prices.get(f"{market_slug.strip().lower()}|{out_norm}")
            if val is not None:
                return val
        if event_slug:
            return self._latest_prices.get(f"{event_slug.strip().lower()}|{out_norm}")
        return None

    async def _dispatch_signal(self, signal_id: int, signal: Signal) -> None:
        """Send instant (<2s) alerts to Pro channel, Pro DM users, watchers, and Discord webhooks."""
        assert self.bot is not None
        self._broadcast_sse(signal_id, signal)
        html_text = format_signal_html(signal, signal_id)
        kb = build_signal_keyboard(signal, signal_id)

        # 1. Pro Channel
        if self.settings.pro_channel_id and not signal.is_sports:
            try:
                await self.bot.send_message(
                    chat_id=self.settings.pro_channel_id,
                    text=html_text,
                    parse_mode=ParseMode.HTML,
                    disable_web_page_preview=True,
                    reply_markup=kb,
                )
            except Exception as exc:
                logger.warning("Pro channel send failed: %s", exc)

        # 2. Active Pro / Server DM Subscribers + Market Watchers
        notified_ids: set[int] = set()
        for user in await self.db.list_active_pro_users():
            if signal.is_sports and not user["include_sports"]:
                continue
            if signal.notional_usdc > 0 and signal.notional_usdc < float(user["min_usd"]):
                continue
            uid = int(user["telegram_id"])
            notified_ids.add(uid)
            try:
                await self.bot.send_message(
                    chat_id=uid,
                    text=html_text,
                    parse_mode=ParseMode.HTML,
                    disable_web_page_preview=True,
                    reply_markup=kb,
                )
            except Exception as exc:
                logger.debug("DM send failed for %s: %s", uid, exc)

        for uid in await self.db.list_watchers_for_slug(signal.market_slug, signal.event_slug):
            if uid in notified_ids:
                continue
            notified_ids.add(uid)
            try:
                await self.bot.send_message(
                    chat_id=uid,
                    text=f"👀 <b>WATCHLIST HIT</b>\n{html_text}",
                    parse_mode=ParseMode.HTML,
                    disable_web_page_preview=True,
                    reply_markup=kb,
                )
            except Exception as exc:
                logger.debug("Watchlist send failed for %s: %s", uid, exc)

        if signal.wallet:
            for uid in await self.db.list_watchers_for_wallet(signal.wallet):
                if uid in notified_ids:
                    continue
                notified_ids.add(uid)
                try:
                    await self.bot.send_message(
                        chat_id=uid,
                        text=f"🎯 <b>TRACKED WALLET ALERT</b>\n{html_text}",
                        parse_mode=ParseMode.HTML,
                        disable_web_page_preview=True,
                        reply_markup=kb,
                    )
                except Exception as exc:
                    logger.debug("Wallet watch send failed for %s: %s", uid, exc)

        # 3. Discord B2B Webhooks + optional default webhook
        if self.settings.default_discord_webhook_url and not signal.is_sports:
            await self.discord.send(self.settings.default_discord_webhook_url, signal, signal_id)

        for hook in await self.db.list_active_discord_webhooks():
            if signal.is_sports and not hook["include_sports"]:
                continue
            if signal.notional_usdc > 0 and signal.notional_usdc < float(hook["min_usd"]):
                continue
            await self.discord.send(str(hook["webhook_url"]), signal, signal_id)

        await self.db.mark_pro_delivered(signal_id)

    async def _handle_ws_tick(self, token_id: str, price: float, ts: float) -> None:
        entry = self._token_market_map.get(token_id)
        if not entry:
            return
        market, outcome = entry
        self._record_price(market.slug, market.event_slug, outcome, price)
        sig = self.spike_detector.record_tick(token_id, price, market, outcome, ts=ts)
        if sig is None:
            return
        sig_id = await self.db.save_signal(sig)
        if sig_id is not None:
            logger.info("ODDS_SPIKE #%d: %s @ %.1fc", sig_id, sig.market_title[:60], sig.price * 100)
            await self._dispatch_signal(sig_id, sig)

    async def _trade_polling_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                trades = await self.pm.fetch_large_trades(
                    min_usdc=self.settings.min_trade_fetch_usdc,
                    limit=50,
                )
                for trade in trades:
                    self._record_price(trade.slug, trade.event_slug, trade.outcome, trade.price)
                    if not trade.proxy_wallet:
                        continue
                    if trade.price < self.settings.min_signal_price or trade.price > self.settings.max_signal_price:
                        continue
                    profile = await self.pm.profile_wallet(trade.proxy_wallet)
                    sig = evaluate_trade(trade, profile, self.settings)
                    if sig is None:
                        continue
                    sig_id = await self.db.save_signal(sig)
                    if sig_id is not None:
                        logger.info(
                            "%s #%d: %s ($%.0f)",
                            sig.kind.value,
                            sig_id,
                            sig.market_title[:60],
                            sig.notional_usdc,
                        )
                        await self._dispatch_signal(sig_id, sig)
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.warning("Trade polling error: %s", exc)

            try:
                await asyncio.wait_for(
                    self._stop_event.wait(), timeout=self.settings.trade_poll_interval_seconds
                )
            except asyncio.TimeoutError:
                pass

    async def _market_refresh_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                markets = await self.pm.fetch_top_markets(limit=self.settings.ws_top_markets_count)
                new_map: dict[str, tuple[MarketInfo, str]] = {}
                for m in markets:
                    for idx, tid in enumerate(m.clob_token_ids):
                        outcome = m.outcomes[idx] if idx < len(m.outcomes) else f"Outcome {idx + 1}"
                        new_map[tid] = (m, outcome)
                self._token_market_map = new_map
                logger.info("Refreshed %d top markets (%d token streams)", len(markets), len(new_map))
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.warning("Market refresh error: %s", exc)

            try:
                await asyncio.wait_for(self._stop_event.wait(), timeout=1800)
            except asyncio.TimeoutError:
                pass

    async def _delayed_free_channel_loop(self) -> None:
        delay_mins = max(1, round(self.settings.free_channel_delay_seconds / 60))
        while not self._stop_event.is_set():
            if self.settings.free_channel_id and self.bot is not None:
                try:
                    pending = await self.db.get_pending_free_channel_signals(
                        time.time(), self.settings.free_channel_delay_seconds
                    )
                    for sig_id, sig in pending:
                        text = format_signal_html(
                            sig,
                            sig_id,
                            delayed_minutes=delay_mins,
                            bot_username=self.bot_username,
                        )
                        await self.bot.send_message(
                            chat_id=self.settings.free_channel_id,
                            text=text,
                            parse_mode=ParseMode.HTML,
                            disable_web_page_preview=True,
                            reply_markup=build_signal_keyboard(sig, sig_id),
                        )
                        await self.db.mark_free_delivered(sig_id)
                except asyncio.CancelledError:
                    raise
                except Exception as exc:
                    logger.warning("Free channel flush error: %s", exc)

            try:
                await asyncio.wait_for(self._stop_event.wait(), timeout=15)
            except asyncio.TimeoutError:
                pass

    async def run(self) -> None:
        if not self.settings.telegram_bot_token or "REPLACE_WITH" in self.settings.telegram_bot_token:
            raise RuntimeError("Set TELEGRAM_BOT_TOKEN in .env before starting the bot.")

        await self.db.init()
        if not self.settings.webapp_url and os.environ.get("RENDER_EXTERNAL_URL"):
            self.settings.webapp_url = os.environ["RENDER_EXTERNAL_URL"].strip().rstrip("/")

        self.bot = Bot(token=self.settings.telegram_bot_token)
        me = await self.bot.get_me()
        self.bot_username = me.username or ""
        logger.info("Starting PolySignal as @%s", self.bot_username)

        dp = Dispatcher()
        dp.include_router(
            build_router(self.db, self.pm, self.verifier, self.ton_verifier, self.settings)
        )

        if self.settings.webapp_url.startswith("https://"):
            try:
                await self.bot.set_chat_menu_button(
                    menu_button=MenuButtonWebApp(
                        text="Open",
                        web_app=WebAppInfo(url=self.settings.webapp_url),
                    )
                )
                logger.info("Configured BotFather/Menu WebApp button -> %s", self.settings.webapp_url)
            except Exception as exc:
                logger.warning("Failed to set MenuButtonWebApp: %s", exc)

        web_runner: web.AppRunner | None = None
        if self.settings.webapp_enabled:
            webapp = create_webapp(
                db=self.db,
                pm_client=self.pm,
                verifier=self.verifier,
                ton_verifier=self.ton_verifier,
                settings=self.settings,
                get_streams_count=lambda: len(self._token_market_map),
                get_live_price=self.get_live_price,
                sse_hub=self,
                bot_username=self.bot_username,
            )
            web_runner = web.AppRunner(webapp)
            await web_runner.setup()
            env_port = os.environ.get("PORT", "").strip()
            bind_host = "0.0.0.0" if env_port else self.settings.webapp_host
            bind_port = int(env_port) if env_port.isdigit() else self.settings.webapp_port
            site = web.TCPSite(web_runner, bind_host, bind_port)
            await site.start()
            logger.info(
                "Mini App server listening at http://%s:%d",
                bind_host,
                bind_port,
            )

        tasks = [
            asyncio.create_task(self._market_refresh_loop(), name="market_refresh"),
            asyncio.create_task(self._trade_polling_loop(), name="trade_polling"),
            asyncio.create_task(self._delayed_free_channel_loop(), name="free_funnel"),
        ]
        if self.settings.enable_websocket_spikes:
            ws_stream = ClobWebSocketStream(self._get_ws_tokens, self._handle_ws_tick)
            tasks.append(asyncio.create_task(ws_stream.run_forever(self._stop_event), name="ws_spikes"))

        try:
            await dp.start_polling(self.bot)
        finally:
            self._stop_event.set()
            for t in tasks:
                t.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            if web_runner is not None:
                await web_runner.cleanup()
            await self.bot.session.close()
            await self.pm.close()
            await self.discord.close()
            await self.db.close()
