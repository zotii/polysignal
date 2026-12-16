# PolySignal — Warm Graphite Swiss Design System

## 1. Audience & Primary Action
- **For:** Active Polymarket prediction-market traders, news-desks, and alpha-hunters on mobile (375px Telegram Mini App) and desktop (1440px execution desk).
- **One primary action:** Scan the live signal ledger in under 2 seconds, jump straight to Polymarket on a high-conviction print, or upgrade to Pro via Zero-KYC TON/USDT-TON checkout.

## 2. Mood (3 Concrete Words)
**Tactile · Industrial · Precise**

## 3. Color Palette (Warm Neutral Graphite — Zero Blue-Cyber Tint, Zero Glass)
- **Background:** `#141416`
- **Surface:** `#1B1B1F`
- **Elevated / Active:** `#242429`
- **Border (Hairline):** `#2E2E35` (Strong hover/focus border: `#3F3F47`)
- **Primary Text:** `#F4F4F2`
- **Muted Text:** `#9B9BA3`
- **ONE Accent (Signal Orange):** `#F97316` (Button ink on accent: `#141416`)
- **Semantic Market Sides:**
  - BUY / Up: `#22C55E` (tinted surface `rgba(34, 197, 94, 0.12)`)
  - SELL / Down: `#EF4444` (tinted surface `rgba(239, 68, 68, 0.12)`)
  - Insider / Pro Lock: `#F97316` (tinted surface `rgba(249, 115, 22, 0.13)`)

## 4. Typography (Google Fonts, Full Latin + Cyrillic)
- **UI & Display:** `IBM Plex Sans` (`400, 500, 600, 700`) — institutional financial trust, razor-sharp Cyrillic & Latin.
- **Tabular Numbers, Odds, Codes & Badges:** `IBM Plex Mono` (`500, 600`) with `font-variant-numeric: tabular-nums`.
- **Type Scale:**
  - KPI / Tier Price: `22px–28px` (`600` Mono)
  - Panel Title: `20px` (`700` Sans, `-0.02em`)
  - Signal Question: `15px` (`500` Sans, `1.4` line-height)
  - Body / Controls: `13px–14px` (`400–600`)
  - Badges / Meta / Labels: `11px–12px` (`500–600`)

## 5. Spacing & Industrial Radii (4/8px Grid)
- **Spacing:** `4px`, `8px`, `12px`, `16px`, `20px`, `24px`.
- **Corner Radius (Braun / Teenage Engineering Precision):**
  - `2px`: probability meter track, square status LED (`6x6px`), active tab top/bottom indicator bars.
  - `4px`: buttons, filter tabs, input fields, badges, side pills, segmented controls.
  - `6px`: ledger container, summary strip, detail inspector, panels, invoice box, popover, toast.
  - **Zero `9999px` pill soup, zero `backdrop-filter` blur, zero neon glow.**

## 6. Section Order & Wireframe
1. **Sticky Matte Topbar (`54px`):** `[Brand + Live 6x6 LED]` | `[Desktop Nav Tabs with 2px orange bottom bar]` `[EN/УКР/РУС Dropdown]` `[Plan Tag]`
2. **3-Cell Summary Strip:** `24h Signals` | `Largest Print` | `Fresh Insiders` (tabular mono).
3. **Controls Bar:** Search input (`40px`) + single-row horizontal filter tabs (`All / Insiders / Smart / Whales / Spikes`) + quick execution toggles (`BUY`, `$0+`, `Sports`).
4. **2-Pane Execution Desk (`1.35fr / 0.9fr` on desktop, stacked + bottom sheet on mobile):**
   - Left: Bordered `6px` Ledger Tape (`1px` hairline rows, 3px left color-coded signal bar, market title, side pill, odds + live delta, USD size, 1-click Polymarket arrow, `2px` probability meter).
   - Right: Sticky Signal Inspector (4-cell KPI grid, evidence bullets, `Open on Polymarket`, `+ Watchlist`, `Follow Wallet`, `PNG Receipt Card`, `Share`).
5. **Watchlist / Filters / Pro Tabs:** Market & Wallet radar lists, `EN/УКР/РУС` & USD threshold switches, 3-tier Zero-KYC TON/Polygon checkout.
6. **Mobile Bottom Dock (`<768px`):** Edge-to-edge solid matte `#1B1B1F` bar with `2px` top `#F97316` indicator on active tab.

## 7. Signature Idea
Braun / Teenage Engineering hardware ledger: every signal row carries a **3px color-coded left-edge hardware marker** (`#F97316` Insider, `#22C55E` Smart Wallet, `#F4F4F2` Whale, `#52525B` Odds Spike) inside a crisp `1px` hairline-divided frame, paired with matching Warm Graphite Swiss `1200x675` PNG receipt cards.
