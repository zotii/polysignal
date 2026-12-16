"""Async Polymarket Gamma API and Data API v2 client with wallet profiling cache."""

from __future__ import annotations

import asyncio
import json
import logging
import time
from typing import Any

import httpx

from polysignal.engine.filters import is_sports_market
from polysignal.engine.models import MarketInfo, Trade, WalletProfile

logger = logging.getLogger(__name__)

GAMMA_BASE = "https://gamma-api.polymarket.com"
DATA_V2_BASE = "https://data-api.polymarket.com/v2"


def _parse_json_list(raw: Any) -> list[Any]:
    if isinstance(raw, list):
        return raw
    if isinstance(raw, str):
        raw = raw.strip()
        if not raw:
            return []
        try:
            parsed = json.loads(raw)
            return parsed if isinstance(parsed, list) else []
        except json.JSONDecodeError:
            return []
    return []


def _to_float(val: Any, default: float = 0.0) -> float:
    try:
        return float(val) if val is not None and val != "" else default
    except (TypeError, ValueError):
        return default


def _to_int(val: Any, default: int = 0) -> int:
    try:
        return int(float(val)) if val is not None and val != "" else default
    except (TypeError, ValueError):
        return default


class PolymarketClient:
    """HTTP client for Polymarket Gamma API and Data API v2."""

    def __init__(
        self,
        timeout: float = 15.0,
        profile_ttl_seconds: int = 900,
        max_cache_entries: int = 2000,
    ) -> None:
        self._client = httpx.AsyncClient(
            timeout=timeout,
            headers={"User-Agent": "PolySignal/1.0 (+https://github.com/zotii)"},
        )
        self._profile_ttl = profile_ttl_seconds
        self._max_cache_entries = max_cache_entries
        self._profile_cache: dict[str, WalletProfile] = {}

    async def close(self) -> None:
        await self._client.aclose()

    async def _get_json(self, url: str, params: dict[str, Any] | None = None) -> Any:
        delay = 1.0
        for attempt in range(4):
            resp = await self._client.get(url, params=params)
            if resp.status_code == 429 or resp.status_code >= 500:
                if attempt == 3:
                    resp.raise_for_status()
                retry_after = _to_float(resp.headers.get("Retry-After"), delay)
                await asyncio.sleep(min(10.0, max(0.5, retry_after)))
                delay *= 2.0
                continue
            resp.raise_for_status()
            return resp.json()
        return None

    @staticmethod
    def _parse_market(item: dict[str, Any]) -> MarketInfo:
        slug = str(item.get("slug") or "")
        events = item.get("events") or []
        event_slug = ""
        if isinstance(events, list) and events and isinstance(events[0], dict):
            event_slug = str(events[0].get("slug") or "")
        if not event_slug:
            event_slug = str(item.get("eventSlug") or item.get("event_slug") or slug)

        outcomes = [str(x) for x in _parse_json_list(item.get("outcomes"))]
        outcome_prices = [_to_float(x) for x in _parse_json_list(item.get("outcomePrices"))]
        clob_token_ids = [str(x) for x in _parse_json_list(item.get("clobTokenIds"))]
        question = str(item.get("question") or item.get("title") or slug)

        return MarketInfo(
            market_id=str(item.get("id") or ""),
            condition_id=str(item.get("conditionId") or item.get("condition_id") or ""),
            question=question,
            slug=slug,
            event_slug=event_slug,
            outcomes=outcomes,
            outcome_prices=outcome_prices,
            clob_token_ids=clob_token_ids,
            volume_24h=_to_float(item.get("volume24hr") or item.get("volumeNum") or item.get("volume")),
            liquidity=_to_float(item.get("liquidityNum") or item.get("liquidity")),
            active=bool(item.get("active", True)),
            closed=bool(item.get("closed", False)),
            is_sports=is_sports_market(question, slug, event_slug),
        )

    async def fetch_top_markets(self, limit: int = 60) -> list[MarketInfo]:
        """Fetch top active non-closed markets ordered by 24h volume."""
        payload = await self._get_json(
            f"{GAMMA_BASE}/markets",
            params={
                "active": "true",
                "closed": "false",
                "order": "volume24hr",
                "ascending": "false",
                "limit": limit,
            },
        )
        if not isinstance(payload, list):
            return []
        return [self._parse_market(item) for item in payload if isinstance(item, dict)]

    async def fetch_market_by_slug(self, slug: str) -> MarketInfo | None:
        """Fetch a single market by market slug or fallback event slug."""
        clean_slug = slug.strip().strip("/")
        if not clean_slug:
            return None

        payload = await self._get_json(f"{GAMMA_BASE}/markets", params={"slug": clean_slug})
        if isinstance(payload, list) and payload and isinstance(payload[0], dict):
            return self._parse_market(payload[0])

        try:
            ev = await self._get_json(f"{GAMMA_BASE}/events/slug/{clean_slug}")
        except httpx.HTTPStatusError:
            return None
        if isinstance(ev, dict):
            markets = ev.get("markets") or []
            if isinstance(markets, list) and markets and isinstance(markets[0], dict):
                market = self._parse_market(markets[0])
                if not market.event_slug:
                    market.event_slug = str(ev.get("slug") or clean_slug)
                return market
        return None

    async def fetch_large_trades(self, min_usdc: float = 2500.0, limit: int = 50) -> list[Trade]:
        """Fetch recent large fills from Data API v2."""
        payload = await self._get_json(
            f"{DATA_V2_BASE}/trades",
            params={
                "filterType": "CASH",
                "filterAmount": int(min_usdc),
                "limit": limit,
            },
        )
        rows = payload.get("data", []) if isinstance(payload, dict) else []
        trades: list[Trade] = []
        for row in rows:
            if not isinstance(row, dict):
                continue
            trades.append(
                Trade(
                    tx_hash=str(row.get("transaction_hash") or ""),
                    proxy_wallet=str(row.get("proxy_wallet") or "").lower(),
                    side=str(row.get("side") or "BUY").upper(),
                    token_id=str(row.get("token_id") or ""),
                    condition_id=str(row.get("condition_id") or ""),
                    size=_to_float(row.get("size")),
                    price=_to_float(row.get("price")),
                    timestamp=_to_int(row.get("timestamp")),
                    title=str(row.get("title") or ""),
                    slug=str(row.get("slug") or ""),
                    event_slug=str(row.get("event_slug") or ""),
                    outcome=str(row.get("outcome") or ""),
                    trader_name=str(row.get("name") or ""),
                    pseudonym=str(row.get("pseudonym") or ""),
                )
            )
        return trades

    async def fetch_wallet_activity(self, wallet: str, limit: int = 25) -> list[dict[str, Any]]:
        payload = await self._get_json(
            f"{DATA_V2_BASE}/activity",
            params={"user": wallet, "limit": limit},
        )
        rows = payload.get("data", []) if isinstance(payload, dict) else []
        return [r for r in rows if isinstance(r, dict)]

    async def fetch_wallet_positions(self, wallet: str, limit: int = 25) -> list[dict[str, Any]]:
        payload = await self._get_json(
            f"{DATA_V2_BASE}/positions",
            params={"user": wallet, "limit": limit},
        )
        rows = payload.get("data", []) if isinstance(payload, dict) else []
        return [r for r in rows if isinstance(r, dict)]

    async def profile_wallet(self, wallet: str, now_ts: float | None = None) -> WalletProfile:
        """Return cached or freshly computed WalletProfile for a proxy wallet."""
        wallet_norm = wallet.strip().lower()
        now = now_ts if now_ts is not None else time.time()

        cached = self._profile_cache.get(wallet_norm)
        if cached and (now - cached.fetched_at) < self._profile_ttl:
            return cached

        activity, positions = await asyncio.gather(
            self.fetch_wallet_activity(wallet_norm, limit=25),
            self.fetch_wallet_positions(wallet_norm, limit=25),
        )

        timestamps: list[int] = []
        markets_seen: set[str] = set()
        for act in activity:
            ts = _to_int(act.get("timestamp") or act.get("block_timestamp"))
            if ts > 0:
                timestamps.append(ts)
            cid = str(act.get("condition_id") or act.get("slug") or "")
            if cid:
                markets_seen.add(cid)

        total_pnl = 0.0
        total_cost = 0.0
        winning = 0
        for pos in positions:
            first_entry = _to_int(pos.get("first_entry_at"))
            if first_entry > 0:
                timestamps.append(first_entry)
            cid = str(pos.get("condition_id") or pos.get("slug") or "")
            if cid:
                markets_seen.add(cid)
            pnl = _to_float(pos.get("total_pnl"))
            cost = _to_float(pos.get("entry_cost_usdc") or pos.get("total_cost_usdc"))
            total_pnl += pnl
            total_cost += cost
            if pnl > 0:
                winning += 1

        positions_count = len(positions)
        win_rate = (winning / positions_count) if positions_count > 0 else 0.0
        roi_pct = ((total_pnl / total_cost) * 100.0) if total_cost > 0 else 0.0
        first_seen_ts = min(timestamps) if timestamps else int(now)

        profile = WalletProfile(
            wallet=wallet_norm,
            activity_count=len(activity),
            first_seen_ts=first_seen_ts,
            unique_markets=len(markets_seen),
            positions_count=positions_count,
            winning_positions=winning,
            total_pnl_usdc=total_pnl,
            total_cost_usdc=total_cost,
            win_rate=win_rate,
            roi_pct=roi_pct,
            fetched_at=now,
        )

        if len(self._profile_cache) >= self._max_cache_entries:
            oldest_key = next(iter(self._profile_cache))
            self._profile_cache.pop(oldest_key, None)
        self._profile_cache[wallet_norm] = profile
        return profile
