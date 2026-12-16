# PolySignal — Design System (`Swiss Signal`)

## 1. Audience & Primary Action
- **Who this is for:** Western and crypto-native Polymarket traders, prediction-market bettors, and Discord alpha community admins opening the Telegram Mini App (375px) or desktop inspector (1440px).
- **One primary action:** Scan high-conviction Polymarket signals (Fresh Insiders, Smart Wallets, Whales, Orderbook Spikes) and activate instant `<2s` alerts via zero-KYC TON/USDT or Polygon USDC.

## 2. Mood
**Crisp. Industrial. High-Contrast.**

## 3. Palette (WCAG AA >= 4.5:1 — Hardware Instrument Upgrade)
- **Chassis Background:** `#E6E3DC` (warm anodized industrial grey)
- **Recessed OLED Telemetry Band:** `#141517` with `#2A2D32` hairline dividers & `#F5F4F0` bone-white figures
- **Surface:** `#FFFFFF` (tactile signal sheets)
- **Text / Structural Ink:** `#141414` (18.4:1 on `#FFFFFF`)
- **Muted Text:** `#404040` / `#525252` (>= 7.7:1 on `#FFFFFF` and `#F2EFE9`)
- **ONE Brand Accent:** `#D93814` (Swiss Signal International Orange — 5.3:1 with `#FFFFFF` text)
- **Tactile Hardware Details:** `1px solid #141414` borders, `0 2px 0 #141414` physical key-cap lip on active controls, 5-bar LED signal meter, calibrated `0–25–50–75–100` Probability Ruler.

## 4. Typography (Google Fonts)
- **Display & UI:** `Instrument Sans` (500, 600, 700) — clean geometric clarity for market questions and controls.
- **Numeric / Terminal / Labels:** `Space Mono` (400, 700) — tabular figures for odds (`22¢ → 74¢`), notional USD (`$18,500`), scores (`92/99`), and uppercase micro-labels.

## 5. Type Scale, Spacing & Radius
- **Type Scale:**
  - Micro-label: `11px` (`Space Mono`, uppercase, `letter-spacing: 0.08em`)
  - Metadata / Tags: `12px–13px` (`Space Mono`, tabular-nums)
  - Body / Market Title: `15px` (`Instrument Sans` 600, `line-height: 1.35`)
  - Sheet / Drawer Heading: `20px` (`Instrument Sans` 700)
  - Pulse Metric KPI: `28px–32px` (`Space Mono` 700)
- **Spacing Scale (4/8px):** `4px`, `8px`, `12px`, `16px`, `24px`.
- **Corner Radius:** `0px` structural grid; `2px` micro-chamfer on interactive buttons and inputs only.

## 6. Section Order & Wireframes
1. **Top Utility Header:** `POLYSIGNAL` wordmark + live stream dot (`LIVE • 120 STREAMS`) + active plan badge (`FREE` / `PRO`) + full-width `1px` bordered search bar (`Search market, slug, or wallet...`).
2. **Pulse Strip (3-Column Rigid Grid):** `SIGNALS` | `TOP BET` | `INSIDERS` separated by `1px solid #111111` vertical rules.
3. **Filter Control Bar:** Flat segmented category tabs (`ALL`, `INSIDERS`, `SMART`, `WHALES`, `SPIKES`) + mechanical `SPORTS` toggle + `MIN BET` selector.
4. **Signal Tape (Main Feed):** Dense editorial rows separated by `1px solid #111111` horizontal rules (not floating cards). Each row shows kind badge, score (`92/99`), relative time, market question, `BUY/SELL OUTCOME • $SIZE`, wallet label, and the **Probability Ruler (`0¢ — 50¢ — 100¢`)**. Clicking opens the **Detail Inspector** (bottom sheet on mobile, right-hand sticky panel on 1440px desktop) with full wallet metrics, `Open on Polymarket`, `+ Watchlist`, and inline **PNG Receipt Card** preview/download.
5. **Bottom Navigation Dock (Mobile/Tablet) / Top-Right Rail Switch (Desktop):** 4 SVG-icon tabs (`Feed`, `Watchlist`, `Filters`, `Pro`). Zero emojis.

## 7. Signature Idea
**The Swiss Probability Ruler & Mechanical Receipt Tape:** Every signal row renders a calibrated `0¢ — 50¢ — 100¢` horizontal scale bar plotting exact entry odds (and directional delta span on spikes), paired with one-tap generation of matching Swiss `1200×675` PNG receipt cards for X and TikTok.
