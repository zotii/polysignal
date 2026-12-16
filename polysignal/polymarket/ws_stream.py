"""Polymarket CLOB Market WebSocket stream with 10s PING heartbeat and backoff."""

from __future__ import annotations

import asyncio
import json
import logging
import time
from collections.abc import Awaitable, Callable
from typing import Any

import websockets

logger = logging.getLogger(__name__)

CLOB_WS_URL = "wss://ws-subscriptions-clob.polymarket.com/ws/market"

PriceTickCallback = Callable[[str, float, float], Awaitable[None]]


def parse_ws_price_events(raw_text: str, now_ts: float | None = None) -> list[tuple[str, float, float]]:
    """Parse CLOB WebSocket JSON payloads into (token_id, price, ts) tuples."""
    if not raw_text or raw_text in ("PONG", "PING"):
        return []
    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError:
        return []

    events = payload if isinstance(payload, list) else [payload]
    now = now_ts if now_ts is not None else time.time()
    ticks: list[tuple[str, float, float]] = []

    for ev in events:
        if not isinstance(ev, dict):
            continue
        ev_type = ev.get("event_type")
        if ev_type == "price_change":
            changes = ev.get("price_changes") or []
            if not isinstance(changes, list):
                continue
            for ch in changes:
                if not isinstance(ch, dict):
                    continue
                asset_id = str(ch.get("asset_id") or "")
                try:
                    price = float(ch.get("price"))
                except (TypeError, ValueError):
                    continue
                if asset_id and 0.0 < price < 1.0:
                    ticks.append((asset_id, price, now))
        elif ev_type == "last_trade_price":
            asset_id = str(ev.get("asset_id") or "")
            try:
                price = float(ev.get("price"))
            except (TypeError, ValueError):
                continue
            if asset_id and 0.0 < price < 1.0:
                ticks.append((asset_id, price, now))
    return ticks


class ClobWebSocketStream:
    """Maintains a resilient WebSocket subscription for a list of CLOB token IDs."""

    def __init__(
        self,
        get_token_ids: Callable[[], list[str]],
        on_price_tick: PriceTickCallback,
        ws_url: str = CLOB_WS_URL,
    ) -> None:
        self._get_token_ids = get_token_ids
        self._on_price_tick = on_price_tick
        self._ws_url = ws_url

    async def _heartbeat(self, ws: Any) -> None:
        while True:
            await asyncio.sleep(10)
            await ws.send("PING")

    async def run_forever(self, stop_event: asyncio.Event) -> None:
        backoff = 2.0
        while not stop_event.is_set():
            token_ids = self._get_token_ids()
            if not token_ids:
                try:
                    await asyncio.wait_for(stop_event.wait(), timeout=5.0)
                except asyncio.TimeoutError:
                    pass
                continue

            try:
                async with websockets.connect(
                    self._ws_url,
                    ping_interval=None,
                    close_timeout=5,
                    max_size=2**22,
                ) as ws:
                    sub_msg = json.dumps(
                        {
                            "type": "market",
                            "assets_ids": token_ids,
                            "custom_feature_enabled": True,
                        }
                    )
                    await ws.send(sub_msg)
                    backoff = 2.0
                    logger.info("Subscribed CLOB WebSocket to %d tokens", len(token_ids))

                    hb_task = asyncio.create_task(self._heartbeat(ws))
                    try:
                        async for raw in ws:
                            if stop_event.is_set():
                                break
                            if isinstance(raw, bytes):
                                raw = raw.decode("utf-8", errors="ignore")
                            for token_id, price, ts in parse_ws_price_events(raw):
                                await self._on_price_tick(token_id, price, ts)
                    finally:
                        hb_task.cancel()
                        try:
                            await hb_task
                        except asyncio.CancelledError:
                            pass
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.warning("CLOB WebSocket error (%s); reconnecting in %.0fs", exc, backoff)
                try:
                    await asyncio.wait_for(stop_event.wait(), timeout=backoff)
                except asyncio.TimeoutError:
                    pass
                backoff = min(60.0, backoff * 2.0)
