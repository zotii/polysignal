"""Telegram bot command and callback handlers."""

from __future__ import annotations

import html
import re
import time
import uuid
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

from aiogram import F, Router
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandObject
from aiogram.types import (
    BufferedInputFile,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    WebAppInfo,
)

from polysignal.billing.crypto_verify import PolygonUSDCVerifier
from polysignal.billing.ton_verify import TonPaymentVerifier
from polysignal.bot.formatters import build_signal_keyboard, format_signal_html
from polysignal.cards import render_signal_card
from polysignal.config import Settings
from polysignal.polymarket.client import PolymarketClient
from polysignal.storage.db import Database

_DISCORD_WEBHOOK_RE = re.compile(
    r"^https://(?:ptb\.|canary\.)?discord(?:app)?\.com/api/webhooks/\d+/[A-Za-z0-9_-]+$"
)
_MIN_BET_STEPS = [2000.0, 5000.0, 10000.0, 25000.0]


def _extract_slug(raw: str) -> str:
    text = raw.strip()
    if text.startswith(("http://", "https://")):
        parsed = urlparse(text)
        parts = [p for p in parsed.path.split("/") if p]
        if len(parts) >= 2 and parts[0] in ("event", "market"):
            return parts[1]
        return parts[-1] if parts else ""
    return text.strip("/")


def _plan_badge(user: dict[str, Any]) -> str:
    now = time.time()
    plan = str(user.get("plan") or "free")
    exp = float(user.get("expires_at") or 0)
    if plan in ("pro", "server") and exp > now:
        dt = datetime.fromtimestamp(exp, tz=timezone.utc).strftime("%Y-%m-%d")
        return f"{plan.upper()} (active until {dt})"
    return "FREE"


def _main_menu_kb(webapp_url: str = "") -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    if webapp_url.startswith("https://"):
        rows.append(
            [InlineKeyboardButton(text="Open PolySignal Terminal", web_app=WebAppInfo(url=webapp_url))]
        )
    rows.extend(
        [
            [
                InlineKeyboardButton(text="Latest Signals", callback_data="menu:latest"),
                InlineKeyboardButton(text="Filters", callback_data="menu:filters"),
            ],
            [
                InlineKeyboardButton(text="Watchlist", callback_data="menu:watchlist"),
                InlineKeyboardButton(text="Upgrade Pro", callback_data="menu:upgrade"),
            ],
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _persistent_reply_kb(webapp_url: str = "") -> ReplyKeyboardMarkup:
    rows = [
        [KeyboardButton(text="Live Signals"), KeyboardButton(text="Filters")],
        [KeyboardButton(text="Watchlist"), KeyboardButton(text="Upgrade Pro")],
    ]
    if webapp_url.startswith("https://"):
        rows.insert(
            0, [KeyboardButton(text="Open PolySignal App", web_app=WebAppInfo(url=webapp_url))]
        )
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True, is_persistent=True)


def _filters_kb(user: dict[str, Any]) -> InlineKeyboardMarkup:
    sports_txt = "Sports: ON" if user["include_sports"] else "Sports: OFF"
    alerts_txt = "DM Alerts: ON" if user["alerts_enabled"] else "DM Alerts: OFF"
    min_txt = f"Min Bet: ${float(user['min_usd']):,.0f}"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=min_txt, callback_data="flt:min_bet"),
                InlineKeyboardButton(text=sports_txt, callback_data="flt:sports"),
            ],
            [InlineKeyboardButton(text=alerts_txt, callback_data="flt:alerts")],
        ]
    )


def _upgrade_kb(settings: Settings) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"Pro 30d — ${settings.price_pro_monthly_usdc:.0f} USDC",
                    callback_data="buy:pro_monthly",
                ),
                InlineKeyboardButton(
                    text=f"Pro 7d — ${settings.price_pro_weekly_usdc:.0f} USDC",
                    callback_data="buy:pro_weekly",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=f"Discord Server 30d — ${settings.price_server_monthly_usdc:.0f} USDC",
                    callback_data="buy:server_monthly",
                )
            ],
        ]
    )


def build_router(
    db: Database,
    pm_client: PolymarketClient,
    verifier: PolygonUSDCVerifier,
    ton_verifier: TonPaymentVerifier,
    settings: Settings,
) -> Router:
    """Create the main aiogram Router with injected dependencies."""
    router = Router()

    async def _send_latest(target: Message, tg_id: int) -> None:
        user = await db.upsert_user(tg_id)
        rows = await db.get_recent_signals(limit=5, include_sports=bool(user["include_sports"]))
        if not rows:
            await target.answer(
                "No signals captured yet — engine is polling live Polymarket trades right now."
            )
            return
        for sig_id, sig in rows:
            await target.answer(
                format_signal_html(sig, sig_id),
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=True,
                reply_markup=build_signal_keyboard(sig, sig_id),
            )

    @router.message(Command("start"))
    async def cmd_start(message: Message) -> None:
        if not message.from_user:
            return
        user = await db.upsert_user(
            message.from_user.id, message.from_user.username or ""
        )
        text = (
            "<b>PolySignal</b> — Real-Time Polymarket Insider &amp; Odds-Spike Radar\n\n"
            f"• Plan: <b>{html.escape(_plan_badge(user))}</b>\n"
            "• Triggers: Fresh Insider Wallets • Smart Wallets • $15k+ Whales • 5c+ Orderbook Spikes\n\n"
            "<b>Commands:</b>\n"
            "/latest — Last 5 detected signals\n"
            "/filters — Min bet &amp; sports noise toggle\n"
            "/watch &lt;url_or_slug&gt; — Track a specific market\n"
            "/lang — Switch language (EN / UK / RU)\n"
            "/upgrade — Instant alerts via TON Wallet (USDT/TON) or Polygon USDC (no KYC)"
        )
        await message.answer(
            text,
            parse_mode=ParseMode.HTML,
            reply_markup=_persistent_reply_kb(settings.webapp_url),
        )
        await message.answer(
            "Quick Actions:",
            reply_markup=_main_menu_kb(settings.webapp_url),
        )

    @router.message(Command("latest"))
    @router.message(F.text == "Live Signals")
    async def cmd_latest(message: Message) -> None:
        if not message.from_user:
            return
        await _send_latest(message, message.from_user.id)

    @router.callback_query(F.data == "menu:latest")
    async def cb_latest(query: CallbackQuery) -> None:
        if query.message:
            await _send_latest(query.message, query.from_user.id)
        await query.answer()

    @router.message(Command("filters"))
    @router.message(F.text == "Filters")
    async def cmd_filters(message: Message) -> None:
        if not message.from_user:
            return
        user = await db.upsert_user(message.from_user.id, message.from_user.username or "")
        await message.answer(
            "<b>Your Alert Filters</b>\nTap any button to adjust:",
            parse_mode=ParseMode.HTML,
            reply_markup=_filters_kb(user),
        )

    @router.callback_query(F.data == "menu:filters")
    async def cb_menu_filters(query: CallbackQuery) -> None:
        user = await db.upsert_user(query.from_user.id, query.from_user.username or "")
        if query.message:
            await query.message.answer(
                "<b>Your Alert Filters</b>\nTap any button to adjust:",
                parse_mode=ParseMode.HTML,
                reply_markup=_filters_kb(user),
            )
        await query.answer()

    @router.callback_query(F.data.startswith("flt:"))
    async def cb_filter_toggle(query: CallbackQuery) -> None:
        action = (query.data or "").split(":", 1)[1]
        user = await db.upsert_user(query.from_user.id)
        if action == "sports":
            user = await db.update_user_filters(
                query.from_user.id, include_sports=not bool(user["include_sports"])
            )
        elif action == "alerts":
            user = await db.update_user_filters(
                query.from_user.id, alerts_enabled=not bool(user["alerts_enabled"])
            )
        elif action == "min_bet":
            curr = float(user["min_usd"])
            nxt = _MIN_BET_STEPS[0]
            for idx, val in enumerate(_MIN_BET_STEPS):
                if abs(curr - val) < 1.0:
                    nxt = _MIN_BET_STEPS[(idx + 1) % len(_MIN_BET_STEPS)]
                    break
            user = await db.update_user_filters(query.from_user.id, min_usd=nxt)

        if query.message:
            await query.message.edit_reply_markup(reply_markup=_filters_kb(user))
        await query.answer("Filters updated")

    @router.message(Command("watch"))
    async def cmd_watch(message: Message, command: CommandObject) -> None:
        if not message.from_user:
            return
        if not command.args:
            await message.answer("Usage: <code>/watch https://polymarket.com/event/slug</code>", parse_mode=ParseMode.HTML)
            return
        slug = _extract_slug(command.args)
        user = await db.upsert_user(message.from_user.id)
        watches = await db.list_watches(message.from_user.id)
        is_pro = user["plan"] in ("pro", "server") and float(user["expires_at"]) > time.time()
        limit = 20 if is_pro else 1
        if len(watches) >= limit and not any(w["slug"] == slug for w in watches):
            await message.answer(
                f"Watchlist limit reached ({limit} slot on current plan). Use /upgrade for 20 slots."
            )
            return

        market = await pm_client.fetch_market_by_slug(slug)
        if not market:
            await message.answer("Could not find an active Polymarket market for that slug/URL.")
            return
        target_slug = market.event_slug or market.slug
        await db.add_watch(message.from_user.id, target_slug, market.question)
        await message.answer(
            f"Watching: <b>{html.escape(market.question)}</b>\nSlug: <code>{html.escape(target_slug)}</code>",
            parse_mode=ParseMode.HTML,
        )

    @router.message(Command("unwatch"))
    async def cmd_unwatch(message: Message, command: CommandObject) -> None:
        if not message.from_user or not command.args:
            await message.answer("Usage: <code>/unwatch slug</code>", parse_mode=ParseMode.HTML)
            return
        slug = _extract_slug(command.args)
        removed = await db.remove_watch(message.from_user.id, slug)
        await message.answer("Removed from watchlist." if removed else "Slug not found in your watchlist.")

    @router.message(Command("watchlist"))
    @router.message(F.text == "Watchlist")
    async def cmd_watchlist(message: Message) -> None:
        if not message.from_user:
            return
        watches = await db.list_watches(message.from_user.id)
        if not watches:
            await message.answer("Your watchlist is empty. Add one with /watch <polymarket_url>")
            return
        lines = ["<b>Your Watchlist:</b>"]
        for w in watches:
            lines.append(f"• {html.escape(w['question'])} (<code>{html.escape(w['slug'])}</code>)")
        await message.answer("\n".join(lines), parse_mode=ParseMode.HTML)

    @router.callback_query(F.data == "menu:watchlist")
    async def cb_watchlist(query: CallbackQuery) -> None:
        if query.message:
            watches = await db.list_watches(query.from_user.id)
            if not watches:
                await query.message.answer("Watchlist is empty. Use /watch <polymarket_url>")
            else:
                lines = ["<b>Your Watchlist:</b>"] + [
                    f"• {html.escape(w['question'])} (<code>{html.escape(w['slug'])}</code>)"
                    for w in watches
                ]
                await query.message.answer("\n".join(lines), parse_mode=ParseMode.HTML)
        await query.answer()

    @router.message(Command("card"))
    async def cmd_card(message: Message, command: CommandObject) -> None:
        if not command.args or not command.args.strip().isdigit():
            await message.answer("Usage: <code>/card 1</code>", parse_mode=ParseMode.HTML)
            return
        sig_id = int(command.args.strip())
        sig = await db.get_signal_by_id(sig_id)
        if not sig:
            await message.answer("Signal ID not found.")
            return
        png_bytes = render_signal_card(sig, signal_id=sig_id)
        await message.answer_photo(
            BufferedInputFile(png_bytes, filename=f"polysignal_{sig_id}.png"),
            caption=f"PolySignal #{sig_id} — {sig.market_title[:120]}",
        )

    @router.callback_query(F.data.startswith("card:"))
    async def cb_card(query: CallbackQuery) -> None:
        raw_id = (query.data or "").split(":", 1)[1]
        if not raw_id.isdigit() or not query.message:
            await query.answer("Invalid signal")
            return
        sig_id = int(raw_id)
        sig = await db.get_signal_by_id(sig_id)
        if not sig:
            await query.answer("Signal not found")
            return
        png_bytes = render_signal_card(sig, signal_id=sig_id)
        await query.message.answer_photo(
            BufferedInputFile(png_bytes, filename=f"polysignal_{sig_id}.png"),
            caption=f"PolySignal #{sig_id}",
        )
        await query.answer()

    @router.message(Command("upgrade"))
    @router.message(F.text == "Upgrade Pro")
    async def cmd_upgrade(message: Message) -> None:
        if not message.from_user:
            return
        user = await db.upsert_user(message.from_user.id)
        text = (
            f"<b>PolySignal Plans</b> (Current: <b>{html.escape(_plan_badge(user))}</b>)\n\n"
            f"⚡ <b>Pro Pass</b> — Instant &lt;2s DM alerts, 20 watchlists, PNG cards\n"
            f"   • ${settings.price_pro_weekly_usdc:.0f} USDC / 7 days  |  ${settings.price_pro_monthly_usdc:.0f} USDC / 30 days\n"
            f"🤖 <b>Discord Server License</b> — Branded live webhook feed for your community\n"
            f"   • ${settings.price_server_monthly_usdc:.0f} USDC / 30 days\n\n"
            "Pay directly via <b>Telegram Wallet / TON Space (USDT or TON)</b> or <b>Polygon USDC</b> — zero KYC."
        )
        await message.answer(text, parse_mode=ParseMode.HTML, reply_markup=_upgrade_kb(settings))

    @router.callback_query(F.data == "menu:upgrade")
    async def cb_upgrade(query: CallbackQuery) -> None:
        if query.message:
            user = await db.upsert_user(query.from_user.id)
            text = (
                f"<b>PolySignal Plans</b> (Current: <b>{html.escape(_plan_badge(user))}</b>)\n\n"
                "Select a plan below to pay via Telegram Wallet / TON Space (USDT/TON) or Polygon USDC:"
            )
            await query.message.answer(text, parse_mode=ParseMode.HTML, reply_markup=_upgrade_kb(settings))
        await query.answer()

    @router.message(Command("lang"))
    async def cmd_lang(message: Message) -> None:
        if not message.from_user:
            return
        await db.upsert_user(message.from_user.id, message.from_user.username or "")
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="English", callback_data="lang:en"),
                    InlineKeyboardButton(text="Українська", callback_data="lang:uk"),
                    InlineKeyboardButton(text="Русский", callback_data="lang:ru"),
                ]
            ]
        )
        await message.answer(
            "Choose interface language / Оберіть мову / Выберите язык:",
            reply_markup=kb,
        )

    @router.callback_query(F.data.startswith("lang:"))
    async def cb_lang(query: CallbackQuery) -> None:
        code = (query.data or "").split(":", 1)[1].strip().lower()
        if code not in ("en", "uk", "ru"):
            await query.answer("Unsupported language")
            return
        await db.update_user_filters(query.from_user.id, lang=code)
        confirm = {
            "en": "Language set to English.",
            "uk": "Мову змінено на українську.",
            "ru": "Язык изменён на русский.",
        }[code]
        if query.message:
            await query.message.answer(confirm)
        await query.answer(confirm)

    @router.callback_query(F.data.startswith("buy:"))
    async def cb_buy(query: CallbackQuery) -> None:
        tier = (query.data or "").split(":", 1)[1]
        plan_map = {
            "pro_monthly": ("pro", 30, settings.price_pro_monthly_usdc),
            "pro_weekly": ("pro", 7, settings.price_pro_weekly_usdc),
            "server_monthly": ("server", 30, settings.price_server_monthly_usdc),
        }
        if tier not in plan_map or not query.message:
            await query.answer("Unknown tier")
            return
        plan, days, amount = plan_map[tier]
        inv_id = uuid.uuid4().hex[:12]
        memo = f"PS-{inv_id[:8].upper()}"
        has_ton = len(settings.ton_wallet_address.strip()) >= 20
        has_poly = (
            len(settings.polygon_wallet_address) == 42
            and settings.polygon_wallet_address != "0x" + "0" * 40
        )
        primary_addr = settings.ton_wallet_address if has_ton else settings.polygon_wallet_address

        await db.create_invoice(
            invoice_id=inv_id,
            telegram_id=query.from_user.id,
            plan=plan,
            duration_days=days,
            amount_usdc=amount,
            wallet_address=primary_addr,
        )

        sections = [f"<b>Invoice #{inv_id}</b> ({plan.upper()} • {days} days • <b>${amount:.2f}</b>)\n"]
        kb_rows: list[list[InlineKeyboardButton]] = []

        if has_ton:
            ton_link = f"ton://transfer/{settings.ton_wallet_address}?text={memo}"
            sections.append(
                "💎 <b>Option A — Telegram Wallet / TON Space (USDT or TON):</b>\n"
                f"• Send <b>${amount:.2f} USDT (TON)</b> or <b>${amount:.2f} in TON</b> to:\n"
                f"<code>{html.escape(settings.ton_wallet_address)}</code>\n"
                f"• <b>REQUIRED Comment / Memo:</b> <code>{memo}</code>\n"
                f"• Quick Wallet Link: <code>{html.escape(ton_link)}</code>\n"
                "• Then tap <b>Check TON Payment</b> below."
            )
            kb_rows.append(
                [InlineKeyboardButton(text="✅ Check TON Payment", callback_data=f"check_ton:{inv_id}")]
            )

        if has_poly:
            sections.append(
                "🟣 <b>Option B — Polygon (USDC / USDC.e):</b>\n"
                f"• Send <b>{amount:.2f} USDC</b> on Polygon to:\n"
                f"<code>{html.escape(settings.polygon_wallet_address)}</code>\n"
                "• Reply with: <code>/verify 0xYOUR_TX_HASH</code>"
            )

        if not has_ton and not has_poly:
            sections.append(
                "⚠️ Payment wallets are not configured yet. Contact the bot owner to activate manually."
            )

        markup = InlineKeyboardMarkup(inline_keyboard=kb_rows) if kb_rows else None
        await query.message.answer("\n\n".join(sections), parse_mode=ParseMode.HTML, reply_markup=markup)
        await query.answer()

    async def _activate_paid_invoice(
        target: Message, inv: dict[str, Any], tx_id: str, amount: float, symbol: str
    ) -> None:
        new_exp = await db.complete_invoice_and_activate(str(inv["invoice_id"]), tx_id)
        dt = datetime.fromtimestamp(new_exp, tz=timezone.utc).strftime("%Y-%m-%d")
        extra = ""
        if inv["plan"] == "server":
            extra = "\n\nNext step: connect your Discord channel with:\n<code>/setwebhook https://discord.com/api/webhooks/... MyServer</code>"
        await target.answer(
            f"✅ Verified <b>${amount:.2f} {html.escape(symbol)}</b>!\n"
            f"Your <b>{str(inv['plan']).upper()}</b> plan is active until <b>{dt}</b>.{extra}",
            parse_mode=ParseMode.HTML,
        )

    @router.callback_query(F.data.startswith("check_ton:"))
    async def cb_check_ton(query: CallbackQuery) -> None:
        inv_id = (query.data or "").split(":", 1)[1]
        inv = await db.get_latest_pending_invoice(query.from_user.id)
        if not inv or str(inv["invoice_id"]) != inv_id:
            await query.answer("No matching pending invoice.", show_alert=True)
            return
        memo = f"PS-{inv_id[:8].upper()}"
        res = await ton_verifier.verify_invoice_memo(memo, float(inv["amount_usdc"]))
        if not res.ok:
            await query.answer(res.error[:180], show_alert=True)
            return
        if await db.is_tx_hash_used(res.tx_id):
            await query.answer("This TON transaction was already redeemed.", show_alert=True)
            return
        if query.message:
            await _activate_paid_invoice(query.message, inv, res.tx_id, res.amount_usd, res.asset_symbol)
        await query.answer("Payment verified!")

    @router.message(Command("verify"))
    async def cmd_verify(message: Message, command: CommandObject) -> None:
        if not message.from_user:
            return
        inv = await db.get_latest_pending_invoice(message.from_user.id)
        if not inv:
            await message.answer("No pending invoice found. Run /upgrade and select a plan first.")
            return

        arg = (command.args or "").strip()
        if not arg or arg.lower() == "ton":
            memo = f"PS-{str(inv['invoice_id'])[:8].upper()}"
            res = await ton_verifier.verify_invoice_memo(memo, float(inv["amount_usdc"]))
            if not res.ok:
                await message.answer(f"TON verification: {res.error}")
                return
            if await db.is_tx_hash_used(res.tx_id):
                await message.answer("This TON transaction has already been redeemed.")
                return
            await _activate_paid_invoice(message, inv, res.tx_id, res.amount_usd, res.asset_symbol)
            return

        if await db.is_tx_hash_used(arg):
            await message.answer("This transaction hash has already been redeemed.")
            return

        res = await verifier.verify_tx(arg, float(inv["amount_usdc"]))
        if not res.ok:
            await message.answer(f"Verification failed: {res.error}")
            return

        await _activate_paid_invoice(message, inv, arg, res.amount_usdc, res.token_symbol)

    @router.message(Command("setwebhook"))
    async def cmd_setwebhook(message: Message, command: CommandObject) -> None:
        if not message.from_user or not command.args:
            await message.answer(
                "Usage: <code>/setwebhook https://discord.com/api/webhooks/ID/TOKEN ServerName</code>",
                parse_mode=ParseMode.HTML,
            )
            return
        parts = command.args.strip().split(maxsplit=1)
        url = parts[0]
        guild_name = parts[1] if len(parts) > 1 else "Discord Server"
        if not _DISCORD_WEBHOOK_RE.match(url):
            await message.answer("Invalid Discord webhook URL.")
            return

        user = await db.upsert_user(message.from_user.id)
        is_owner = message.from_user.id in settings.owner_ids_set
        has_server = (
            user["plan"] == "server" and float(user["expires_at"]) > time.time()
        )
        if not (is_owner or has_server):
            await message.answer("Discord webhook feed requires an active Server License (/upgrade).")
            return

        exp = float(user["expires_at"]) if has_server else time.time() + 365 * 86400.0
        await db.upsert_discord_webhook(
            owner_telegram_id=message.from_user.id,
            guild_name=guild_name,
            webhook_url=url,
            expires_at=exp,
            min_usd=float(user["min_usd"]),
            include_sports=bool(user["include_sports"]),
        )
        await message.answer(f"✅ Discord webhook saved for <b>{html.escape(guild_name)}</b>!", parse_mode=ParseMode.HTML)

    @router.message(Command("admin"))
    async def cmd_admin(message: Message) -> None:
        if not message.from_user or message.from_user.id not in settings.owner_ids_set:
            return
        stats = await db.get_stats()
        await message.answer(
            "<b>PolySignal Admin Stats</b>\n"
            f"• Users: {stats['users_total']} (Pro/Server active: {stats['users_pro']})\n"
            f"• Signals stored: {stats['signals_total']}\n"
            f"• Paid invoices: {stats['paid_invoices']}\n"
            f"• Active Discord webhooks: {stats['active_webhooks']}",
            parse_mode=ParseMode.HTML,
        )

    @router.message(Command("grant"))
    async def cmd_grant(message: Message, command: CommandObject) -> None:
        if not message.from_user or message.from_user.id not in settings.owner_ids_set:
            return
        if not command.args:
            await message.answer("Usage: <code>/grant tg_id pro|server days</code>", parse_mode=ParseMode.HTML)
            return
        parts = command.args.strip().split()
        if len(parts) != 3 or not parts[0].isdigit() or not parts[2].isdigit() or parts[1] not in ("pro", "server"):
            await message.answer("Usage: <code>/grant tg_id pro|server days</code>", parse_mode=ParseMode.HTML)
            return
        target_id = int(parts[0])
        plan = parts[1]
        days = int(parts[2])
        exp = await db.grant_plan(target_id, plan, days)
        dt = datetime.fromtimestamp(exp, tz=timezone.utc).strftime("%Y-%m-%d")
        await message.answer(f"Granted {plan.upper()} to {target_id} until {dt}.")

    return router
