"""Async SQLite (WAL) database for users, watchlists, signals, invoices, and B2B webhooks."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import aiosqlite

from polysignal.engine.models import Signal, SignalKind

_DEFAULT_KINDS = "FRESH_INSIDER,SMART_WALLET,CONVICTION_WHALE,ODDS_SPIKE"


class Database:
    """Thread-safe / single-connection async SQLite WAL store."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self._conn: aiosqlite.Connection | None = None

    async def init(self) -> None:
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = await aiosqlite.connect(self.db_path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA journal_mode=WAL;")
        await self._conn.execute("PRAGMA synchronous=NORMAL;")
        await self._conn.execute("PRAGMA busy_timeout=5000;")
        await self._create_schema()

    async def close(self) -> None:
        if self._conn is not None:
            await self._conn.close()
            self._conn = None

    @property
    def conn(self) -> aiosqlite.Connection:
        if self._conn is None:
            raise RuntimeError("Database not initialized. Call await db.init() first.")
        return self._conn

    async def _create_schema(self) -> None:
        await self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                username TEXT DEFAULT '',
                plan TEXT NOT NULL DEFAULT 'free',
                expires_at REAL NOT NULL DEFAULT 0,
                min_usd REAL NOT NULL DEFAULT 3000,
                include_sports INTEGER NOT NULL DEFAULT 0,
                alerts_enabled INTEGER NOT NULL DEFAULT 1,
                enabled_kinds TEXT NOT NULL DEFAULT 'FRESH_INSIDER,SMART_WALLET,CONVICTION_WHALE,ODDS_SPIKE',
                lang TEXT NOT NULL DEFAULT 'en',
                created_at REAL NOT NULL
            );

            CREATE TABLE IF NOT EXISTS watchlists (
                telegram_id INTEGER NOT NULL,
                slug TEXT NOT NULL,
                question TEXT NOT NULL,
                added_at REAL NOT NULL,
                PRIMARY KEY (telegram_id, slug)
            );

            CREATE TABLE IF NOT EXISTS wallet_watches (
                telegram_id INTEGER NOT NULL,
                wallet TEXT NOT NULL,
                label TEXT NOT NULL,
                added_at REAL NOT NULL,
                PRIMARY KEY (telegram_id, wallet)
            );
            CREATE INDEX IF NOT EXISTS idx_wallet_watches_wallet ON wallet_watches(wallet);

            CREATE TABLE IF NOT EXISTS signals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                signal_hash TEXT UNIQUE NOT NULL,
                kind TEXT NOT NULL,
                severity INTEGER NOT NULL,
                market_title TEXT NOT NULL,
                market_slug TEXT NOT NULL,
                event_slug TEXT NOT NULL,
                condition_id TEXT NOT NULL,
                outcome TEXT NOT NULL,
                side TEXT NOT NULL,
                price REAL NOT NULL,
                previous_price REAL,
                notional_usdc REAL NOT NULL,
                wallet TEXT NOT NULL,
                wallet_label TEXT NOT NULL,
                wallet_age_hours REAL,
                wallet_markets_count INTEGER,
                wallet_win_rate REAL,
                wallet_total_pnl REAL,
                tx_hash TEXT NOT NULL,
                is_sports INTEGER NOT NULL,
                reason_json TEXT NOT NULL,
                detected_at REAL NOT NULL,
                delivered_pro_at REAL NOT NULL DEFAULT 0,
                delivered_free_at REAL NOT NULL DEFAULT 0
            );

            CREATE INDEX IF NOT EXISTS idx_signals_detected_at ON signals(detected_at DESC);
            CREATE INDEX IF NOT EXISTS idx_signals_free_pending ON signals(delivered_free_at, detected_at);

            CREATE TABLE IF NOT EXISTS invoices (
                invoice_id TEXT PRIMARY KEY,
                telegram_id INTEGER NOT NULL,
                plan TEXT NOT NULL,
                duration_days INTEGER NOT NULL,
                amount_usdc REAL NOT NULL,
                chain TEXT NOT NULL DEFAULT 'polygon',
                wallet_address TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                tx_hash TEXT UNIQUE,
                created_at REAL NOT NULL,
                paid_at REAL NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS discord_webhooks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_telegram_id INTEGER NOT NULL,
                guild_name TEXT NOT NULL,
                webhook_url TEXT UNIQUE NOT NULL,
                min_usd REAL NOT NULL DEFAULT 3000,
                include_sports INTEGER NOT NULL DEFAULT 0,
                expires_at REAL NOT NULL,
                created_at REAL NOT NULL
            );
            """
        )
        async with self.conn.execute("PRAGMA table_info(users)") as cur:
            cols = {str(r["name"]) for r in await cur.fetchall()}
        if "lang" not in cols:
            await self.conn.execute(
                "ALTER TABLE users ADD COLUMN lang TEXT NOT NULL DEFAULT 'en'"
            )
        await self.conn.commit()

    # ---- Users ----

    async def upsert_user(self, telegram_id: int, username: str = "") -> dict[str, Any]:
        now = time.time()
        await self.conn.execute(
            """
            INSERT INTO users (telegram_id, username, created_at)
            VALUES (?, ?, ?)
            ON CONFLICT(telegram_id) DO UPDATE SET
                username = CASE WHEN excluded.username != '' THEN excluded.username ELSE users.username END
            """,
            (telegram_id, username or "", now),
        )
        await self.conn.commit()
        user = await self.get_user(telegram_id)
        assert user is not None
        return user

    async def get_user(self, telegram_id: int) -> dict[str, Any] | None:
        async with self.conn.execute(
            "SELECT * FROM users WHERE telegram_id = ?", (telegram_id,)
        ) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None

    async def update_user_filters(
        self,
        telegram_id: int,
        *,
        min_usd: float | None = None,
        include_sports: bool | None = None,
        alerts_enabled: bool | None = None,
        lang: str | None = None,
    ) -> dict[str, Any]:
        user = await self.upsert_user(telegram_id)
        new_min = min_usd if min_usd is not None else float(user["min_usd"])
        new_sports = int(include_sports) if include_sports is not None else int(user["include_sports"])
        new_alerts = int(alerts_enabled) if alerts_enabled is not None else int(user["alerts_enabled"])
        current_lang = str(user.get("lang") or "en")
        if lang is not None and lang in ("en", "uk", "ru"):
            new_lang = lang
        else:
            new_lang = current_lang
        await self.conn.execute(
            "UPDATE users SET min_usd = ?, include_sports = ?, alerts_enabled = ?, lang = ? WHERE telegram_id = ?",
            (new_min, new_sports, new_alerts, new_lang, telegram_id),
        )
        await self.conn.commit()
        updated = await self.get_user(telegram_id)
        assert updated is not None
        return updated

    async def grant_plan(
        self, telegram_id: int, plan: str, duration_days: int, now_ts: float | None = None
    ) -> float:
        now = now_ts if now_ts is not None else time.time()
        user = await self.upsert_user(telegram_id)
        base = max(now, float(user["expires_at"])) if user["plan"] == plan else now
        new_exp = base + duration_days * 86400.0
        await self.conn.execute(
            "UPDATE users SET plan = ?, expires_at = ? WHERE telegram_id = ?",
            (plan, new_exp, telegram_id),
        )
        await self.conn.commit()
        return new_exp

    async def list_active_pro_users(self, now_ts: float | None = None) -> list[dict[str, Any]]:
        now = now_ts if now_ts is not None else time.time()
        async with self.conn.execute(
            """
            SELECT * FROM users
            WHERE alerts_enabled = 1 AND plan IN ('pro', 'server') AND expires_at > ?
            """,
            (now,),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]

    # ---- Watchlists ----

    async def add_watch(self, telegram_id: int, slug: str, question: str) -> None:
        await self.upsert_user(telegram_id)
        await self.conn.execute(
            """
            INSERT OR REPLACE INTO watchlists (telegram_id, slug, question, added_at)
            VALUES (?, ?, ?, ?)
            """,
            (telegram_id, slug, question, time.time()),
        )
        await self.conn.commit()

    async def remove_watch(self, telegram_id: int, slug: str) -> bool:
        cur = await self.conn.execute(
            "DELETE FROM watchlists WHERE telegram_id = ? AND slug = ?",
            (telegram_id, slug),
        )
        await self.conn.commit()
        return cur.rowcount > 0

    async def list_watches(self, telegram_id: int) -> list[dict[str, Any]]:
        async with self.conn.execute(
            "SELECT * FROM watchlists WHERE telegram_id = ? ORDER BY added_at DESC",
            (telegram_id,),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]

    async def list_watchers_for_slug(self, slug: str, event_slug: str = "") -> list[int]:
        async with self.conn.execute(
            "SELECT DISTINCT telegram_id FROM watchlists WHERE slug = ? OR slug = ?",
            (slug, event_slug or slug),
        ) as cur:
            return [int(r["telegram_id"]) for r in await cur.fetchall()]

    # ---- Wallet Watches ----

    async def add_wallet_watch(self, telegram_id: int, wallet: str, label: str) -> None:
        await self.upsert_user(telegram_id)
        await self.conn.execute(
            """
            INSERT OR REPLACE INTO wallet_watches (telegram_id, wallet, label, added_at)
            VALUES (?, ?, ?, ?)
            """,
            (telegram_id, wallet.strip().lower(), label.strip(), time.time()),
        )
        await self.conn.commit()

    async def remove_wallet_watch(self, telegram_id: int, wallet: str) -> bool:
        cur = await self.conn.execute(
            "DELETE FROM wallet_watches WHERE telegram_id = ? AND wallet = ?",
            (telegram_id, wallet.strip().lower()),
        )
        await self.conn.commit()
        return cur.rowcount > 0

    async def list_wallet_watches(self, telegram_id: int) -> list[dict[str, Any]]:
        async with self.conn.execute(
            "SELECT * FROM wallet_watches WHERE telegram_id = ? ORDER BY added_at DESC",
            (telegram_id,),
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]

    async def list_watchers_for_wallet(self, wallet: str) -> list[int]:
        w_norm = wallet.strip().lower()
        if not w_norm:
            return []
        async with self.conn.execute(
            "SELECT DISTINCT telegram_id FROM wallet_watches WHERE wallet = ?",
            (w_norm,),
        ) as cur:
            return [int(r["telegram_id"]) for r in await cur.fetchall()]

    # ---- Signals ----

    @staticmethod
    def _row_to_signal(row: aiosqlite.Row | dict[str, Any]) -> tuple[int, Signal]:
        d = dict(row)
        sig = Signal(
            signal_hash=str(d["signal_hash"]),
            kind=SignalKind(d["kind"]),
            severity=int(d["severity"]),
            market_title=str(d["market_title"]),
            market_slug=str(d["market_slug"]),
            event_slug=str(d["event_slug"]),
            condition_id=str(d["condition_id"]),
            outcome=str(d["outcome"]),
            side=str(d["side"]),
            price=float(d["price"]),
            previous_price=float(d["previous_price"]) if d["previous_price"] is not None else None,
            notional_usdc=float(d["notional_usdc"]),
            wallet=str(d["wallet"]),
            wallet_label=str(d["wallet_label"]),
            wallet_age_hours=float(d["wallet_age_hours"]) if d["wallet_age_hours"] is not None else None,
            wallet_markets_count=int(d["wallet_markets_count"]) if d["wallet_markets_count"] is not None else None,
            wallet_win_rate=float(d["wallet_win_rate"]) if d["wallet_win_rate"] is not None else None,
            wallet_total_pnl=float(d["wallet_total_pnl"]) if d["wallet_total_pnl"] is not None else None,
            tx_hash=str(d["tx_hash"]),
            is_sports=bool(d["is_sports"]),
            detected_at=float(d["detected_at"]),
            reason_lines=json.loads(d["reason_json"]),
        )
        return int(d["id"]), sig

    async def save_signal(self, sig: Signal) -> int | None:
        """Persist signal; return new row ID or None if duplicate signal_hash."""
        cur = await self.conn.execute(
            """
            INSERT OR IGNORE INTO signals (
                signal_hash, kind, severity, market_title, market_slug, event_slug,
                condition_id, outcome, side, price, previous_price, notional_usdc,
                wallet, wallet_label, wallet_age_hours, wallet_markets_count,
                wallet_win_rate, wallet_total_pnl, tx_hash, is_sports, reason_json, detected_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                sig.signal_hash,
                sig.kind.value,
                sig.severity,
                sig.market_title,
                sig.market_slug,
                sig.event_slug,
                sig.condition_id,
                sig.outcome,
                sig.side,
                sig.price,
                sig.previous_price,
                sig.notional_usdc,
                sig.wallet,
                sig.wallet_label,
                sig.wallet_age_hours,
                sig.wallet_markets_count,
                sig.wallet_win_rate,
                sig.wallet_total_pnl,
                sig.tx_hash,
                int(sig.is_sports),
                json.dumps(sig.reason_lines),
                sig.detected_at,
            ),
        )
        await self.conn.commit()
        if cur.rowcount == 0:
            return None
        return int(cur.lastrowid)

    async def get_signal_by_id(self, signal_id: int) -> Signal | None:
        async with self.conn.execute("SELECT * FROM signals WHERE id = ?", (signal_id,)) as cur:
            row = await cur.fetchone()
            if not row:
                return None
            return self._row_to_signal(row)[1]

    async def get_recent_signals(
        self, limit: int = 5, *, include_sports: bool = False
    ) -> list[tuple[int, Signal]]:
        sql = "SELECT * FROM signals"
        if not include_sports:
            sql += " WHERE is_sports = 0"
        sql += " ORDER BY detected_at DESC LIMIT ?"
        async with self.conn.execute(sql, (limit,)) as cur:
            rows = await cur.fetchall()
            return [self._row_to_signal(r) for r in rows]

    async def query_signals(
        self,
        *,
        kind: str = "ALL",
        side: str = "ALL",
        include_sports: bool = False,
        search: str = "",
        min_usd: float = 0.0,
        limit: int = 30,
    ) -> list[tuple[int, Signal]]:
        clauses: list[str] = []
        params: list[Any] = []
        if kind and kind != "ALL":
            clauses.append("kind = ?")
            params.append(kind)
        if side and side.upper() in ("BUY", "SELL"):
            clauses.append("UPPER(side) = ?")
            params.append(side.upper())
        if not include_sports:
            clauses.append("is_sports = 0")
        if min_usd > 0:
            clauses.append("(notional_usdc >= ? OR kind = 'ODDS_SPIKE')")
            params.append(min_usd)
        if search.strip():
            like = f"%{search.strip()}%"
            clauses.append("(market_title LIKE ? OR market_slug LIKE ? OR wallet_label LIKE ?)")
            params.extend([like, like, like])

        sql = "SELECT * FROM signals"
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY detected_at DESC LIMIT ?"
        params.append(limit)
        async with self.conn.execute(sql, params) as cur:
            rows = await cur.fetchall()
            return [self._row_to_signal(r) for r in rows]

    async def get_overview_metrics(self, now_ts: float | None = None) -> dict[str, Any]:
        now = now_ts if now_ts is not None else time.time()
        cutoff = now - 86400.0
        async with self.conn.execute(
            """
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(CASE WHEN kind = 'FRESH_INSIDER' THEN 1 ELSE 0 END), 0) AS insiders,
                COALESCE(SUM(CASE WHEN kind = 'SMART_WALLET' THEN 1 ELSE 0 END), 0) AS smart,
                COALESCE(SUM(CASE WHEN kind = 'CONVICTION_WHALE' THEN 1 ELSE 0 END), 0) AS whales,
                COALESCE(SUM(CASE WHEN kind = 'ODDS_SPIKE' THEN 1 ELSE 0 END), 0) AS spikes,
                COALESCE(MAX(notional_usdc), 0) AS top_bet
            FROM signals
            WHERE detected_at >= ?
            """,
            (cutoff,),
        ) as cur:
            row = await cur.fetchone()
            if not row:
                return {"total": 0, "insiders": 0, "smart": 0, "whales": 0, "spikes": 0, "top_bet": 0.0}
            return {
                "total": int(row["total"]),
                "insiders": int(row["insiders"]),
                "smart": int(row["smart"]),
                "whales": int(row["whales"]),
                "spikes": int(row["spikes"]),
                "top_bet": float(row["top_bet"]),
            }

    async def get_pending_free_channel_signals(
        self, now_ts: float, delay_seconds: int
    ) -> list[tuple[int, Signal]]:
        cutoff = now_ts - delay_seconds
        async with self.conn.execute(
            """
            SELECT * FROM signals
            WHERE delivered_free_at = 0 AND is_sports = 0 AND detected_at <= ?
            ORDER BY detected_at ASC LIMIT 10
            """,
            (cutoff,),
        ) as cur:
            rows = await cur.fetchall()
            return [self._row_to_signal(r) for r in rows]

    async def mark_pro_delivered(self, signal_id: int) -> None:
        await self.conn.execute(
            "UPDATE signals SET delivered_pro_at = ? WHERE id = ?", (time.time(), signal_id)
        )
        await self.conn.commit()

    async def mark_free_delivered(self, signal_id: int) -> None:
        await self.conn.execute(
            "UPDATE signals SET delivered_free_at = ? WHERE id = ?", (time.time(), signal_id)
        )
        await self.conn.commit()

    # ---- Invoices & Billing ----

    async def create_invoice(
        self,
        invoice_id: str,
        telegram_id: int,
        plan: str,
        duration_days: int,
        amount_usdc: float,
        wallet_address: str,
    ) -> None:
        await self.upsert_user(telegram_id)
        await self.conn.execute(
            """
            INSERT INTO invoices (
                invoice_id, telegram_id, plan, duration_days, amount_usdc, wallet_address, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (invoice_id, telegram_id, plan, duration_days, amount_usdc, wallet_address.lower(), time.time()),
        )
        await self.conn.commit()

    async def get_latest_pending_invoice(self, telegram_id: int) -> dict[str, Any] | None:
        async with self.conn.execute(
            """
            SELECT * FROM invoices
            WHERE telegram_id = ? AND status = 'pending'
            ORDER BY created_at DESC LIMIT 1
            """,
            (telegram_id,),
        ) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None

    async def is_tx_hash_used(self, tx_hash: str) -> bool:
        async with self.conn.execute(
            "SELECT 1 FROM invoices WHERE lower(tx_hash) = lower(?)", (tx_hash,)
        ) as cur:
            return await cur.fetchone() is not None

    async def complete_invoice_and_activate(
        self, invoice_id: str, tx_hash: str, now_ts: float | None = None
    ) -> float:
        now = now_ts if now_ts is not None else time.time()
        async with self.conn.execute(
            "SELECT * FROM invoices WHERE invoice_id = ? AND status = 'pending'", (invoice_id,)
        ) as cur:
            row = await cur.fetchone()
        if not row:
            raise ValueError("Pending invoice not found.")
        inv = dict(row)

        await self.conn.execute(
            "UPDATE invoices SET status = 'paid', tx_hash = ?, paid_at = ? WHERE invoice_id = ?",
            (tx_hash.lower(), now, invoice_id),
        )
        new_exp = await self.grant_plan(
            int(inv["telegram_id"]), str(inv["plan"]), int(inv["duration_days"]), now_ts=now
        )
        return new_exp

    # ---- Discord B2B Webhooks ----

    async def upsert_discord_webhook(
        self,
        owner_telegram_id: int,
        guild_name: str,
        webhook_url: str,
        expires_at: float,
        min_usd: float = 3000.0,
        include_sports: bool = False,
    ) -> None:
        await self.conn.execute(
            """
            INSERT INTO discord_webhooks (
                owner_telegram_id, guild_name, webhook_url, min_usd, include_sports, expires_at, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(webhook_url) DO UPDATE SET
                owner_telegram_id = excluded.owner_telegram_id,
                guild_name = excluded.guild_name,
                expires_at = excluded.expires_at
            """,
            (owner_telegram_id, guild_name, webhook_url, min_usd, int(include_sports), expires_at, time.time()),
        )
        await self.conn.commit()

    async def list_active_discord_webhooks(self, now_ts: float | None = None) -> list[dict[str, Any]]:
        now = now_ts if now_ts is not None else time.time()
        async with self.conn.execute(
            "SELECT * FROM discord_webhooks WHERE expires_at > ?", (now,)
        ) as cur:
            return [dict(r) for r in await cur.fetchall()]

    async def get_stats(self) -> dict[str, int]:
        now = time.time()
        stats: dict[str, int] = {}
        for key, query, params in [
            ("users_total", "SELECT COUNT(*) FROM users", ()),
            ("users_pro", "SELECT COUNT(*) FROM users WHERE plan IN ('pro','server') AND expires_at > ?", (now,)),
            ("signals_total", "SELECT COUNT(*) FROM signals", ()),
            ("paid_invoices", "SELECT COUNT(*) FROM invoices WHERE status = 'paid'", ()),
            ("active_webhooks", "SELECT COUNT(*) FROM discord_webhooks WHERE expires_at > ?", (now,)),
        ]:
            async with self.conn.execute(query, params) as cur:
                row = await cur.fetchone()
                stats[key] = int(row[0]) if row else 0
        return stats
