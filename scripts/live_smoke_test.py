"""Live smoke test against real Polymarket Gamma/Data v2 APIs and Polygon RPC."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from polysignal.cards import render_signal_card  # noqa: E402
from polysignal.config import Settings  # noqa: E402
from polysignal.engine.filters import evaluate_trade, is_sports_market  # noqa: E402
from polysignal.polymarket.client import PolymarketClient  # noqa: E402


async def main() -> int:
    settings = Settings()
    pm = PolymarketClient()
    try:
        markets = await pm.fetch_top_markets(limit=15)
        print(f"Gamma top markets fetched: {len(markets)}")
        if not markets:
            print("ERROR: No markets returned from Gamma API.")
            return 1
        print(f"  Top market: {markets[0].question} (24h vol: ${markets[0].volume_24h:,.0f})")

        trades = await pm.fetch_large_trades(min_usdc=settings.min_trade_fetch_usdc, limit=25)
        print(f"Data API v2 large trades fetched (>=${settings.min_trade_fetch_usdc:,.0f}): {len(trades)}")

        extreme_skipped = 0
        sports_count = 0
        detected = []
        for t in trades:
            if t.price < settings.min_signal_price or t.price > settings.max_signal_price:
                extreme_skipped += 1
                continue
            if is_sports_market(t.title, t.slug, t.event_slug):
                sports_count += 1
            if not t.proxy_wallet:
                continue
            profile = await pm.profile_wallet(t.proxy_wallet)
            sig = evaluate_trade(t, profile, settings)
            if sig is not None:
                detected.append(sig)

        print(f"  Filtered extreme-odds sweeps/dust: {extreme_skipped}")
        print(f"  Sports trades tagged: {sports_count}")
        print(f"  Actionable signals detected: {len(detected)}")
        for s in detected[:3]:
            print(
                f"    -> [{s.kind.value}] score={s.severity} ${s.notional_usdc:,.0f} "
                f"{s.side} {s.outcome} @ {s.price*100:.1f}c | {s.market_title[:70]}"
            )

        # Verify Polygon RPC connectivity
        async with httpx.AsyncClient(timeout=10.0) as client:
            rpc_resp = await client.post(
                settings.polygon_rpc_url,
                json={"jsonrpc": "2.0", "method": "eth_chainId", "params": [], "id": 1},
            )
            rpc_resp.raise_for_status()
            chain_id = rpc_resp.json().get("result")
            print(f"Polygon RPC chainId: {chain_id}")
            if chain_id != "0x89":
                print(f"ERROR: Unexpected Polygon chainId {chain_id}")
                return 1

        # Render sample PNG card from first real signal or top market fallback
        out_dir = ROOT / "output"
        out_dir.mkdir(exist_ok=True)
        if detected:
            card_bytes = render_signal_card(detected[0], signal_id=1)
        else:
            from polysignal.engine.models import Signal, SignalKind
            import time

            m0 = markets[0]
            fallback = Signal(
                signal_hash="smoke",
                kind=SignalKind.ODDS_SPIKE,
                severity=85,
                market_title=m0.question,
                market_slug=m0.slug,
                event_slug=m0.event_slug,
                condition_id=m0.condition_id,
                outcome=m0.outcomes[0] if m0.outcomes else "Yes",
                side="BUY",
                price=m0.outcome_prices[0] if m0.outcome_prices else 0.5,
                previous_price=0.42,
                notional_usdc=0.0,
                wallet="",
                wallet_label="Live Smoke Preview",
                wallet_age_hours=None,
                wallet_markets_count=None,
                wallet_win_rate=None,
                wallet_total_pnl=None,
                tx_hash="",
                is_sports=m0.is_sports,
                detected_at=time.time(),
                reason_lines=[f"24h Volume: ${m0.volume_24h:,.0f}", "Live Gamma API market preview"],
            )
            card_bytes = render_signal_card(fallback, signal_id=1)

        out_path = out_dir / "sample_signal_card.png"
        out_path.write_bytes(card_bytes)
        print(f"Rendered sample PNG card: {out_path} ({len(card_bytes)} bytes)")
        return 0
    finally:
        await pm.close()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
