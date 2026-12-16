# PolySignal

Real-time Polymarket **Fresh-Insider**, **Proven Smart-Wallet**, **Whale Conviction**, and **Orderbook Velocity Spike** radar for **Telegram** and **Discord**, with zero-proxy public API ingestion, viral PNG receipt cards, and self-custodial Polygon USDC subscription verification.

## Features
- **3-Trigger Trade Engine (`polysignal/engine/filters.py`):**
  - `FRESH_INSIDER` — newly funded wallets (`<= 72h`, low activity/market count) placing concentrated bets (`>= $3,000`).
  - `SMART_WALLET` — wallets with `>= 60%` win rate and `+$5,000` tracked PnL across `>= 5` positions.
  - `CONVICTION_WHALE` — single fills `>= $15,000`.
  - Anti-noise filtering rejects `<= 4¢` dust and `>= 92¢` sweeps, and tags live sports markets separately.
- **Live CLOB WebSocket Spike Detector (`polysignal/polymarket/ws_stream.py` + `spike_detector.py`):**
  - Subscribes to top active markets on `wss://ws-subscriptions-clob.polymarket.com/ws/market` with 10s `PING` keep-alive and alerts on `>= 5¢` moves within 60s (with 10m cooldown deduplication).
- **Delayed Free Channel -> Instant Pro Funnel (`polysignal/runner.py`):**
  - Posts signals to `FREE_CHANNEL_ID` after `FREE_CHANNEL_DELAY_SECONDS` (default 5 min) with a CTA, while `PRO_CHANNEL_ID`, Pro DMs, Watchlists, and B2B Discord webhooks receive alerts in `<2s`.
- **Viral 1200×675 PNG Receipt Cards (`polysignal/cards.py`):**
  - One-tap PNG generation via `/card <id>` or inline button for X (Twitter) and TikTok/Reels.
- **Zero-KYC Polygon USDC Billing (`polysignal/billing/crypto_verify.py`):**
  - Verifies both native `USDC` and bridged `USDC.e` transfers directly against Polygon JSON-RPC (`eth_getTransactionReceipt`) with atomic anti-replay protection in SQLite WAL.

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env with TELEGRAM_BOT_TOKEN, OWNER_TELEGRAM_IDS, and POLYGON_WALLET_ADDRESS
.\.venv\Scripts\python.exe main.py
```

## Verification

```powershell
.\.venv\Scripts\pytest.exe -v
.\.venv\Scripts\python.exe scripts\live_smoke_test.py
```
