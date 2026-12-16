# PolySignal — Design System (`Obsidian Execution Desk`)

## 1. Audience & Primary Action
- **Who this is for:** Western and crypto-native Polymarket traders & Discord alpha admins using Telegram Dark Mode or desktop browsers.
- **One primary action:** Scan live high-conviction Polymarket signals (Fresh Insiders, Smart Wallets, Whales, Odds Spikes) and unlock `<2s` alerts via zero-KYC TON Space / Polygon USDC.

## 2. Mood
**Surgical. Calm. Institutional.**

## 3. Palette (WCAG AA >= 4.5:1 — Linear × Coinbase Advanced × Telegram Dark)
- **Canvas (`bg`):** `#0B0D11` (deep obsidian)
- **Surface (`surface`):** `#12161D` (feed containers, sheets, sticky header)
- **Elevated (`elevated`):** `#191F29` (hover rows, active controls, metric tiles, inputs)
- **Hairline (`border`):** `#232B38` (`1px` subtle dividers + faint `inset 0 1px 0 rgba(255,255,255,0.04)` catch-light)
- **Primary Text (`text`):** `#F3F5F8` (~16:1 on `#12161D`)
- **Muted Text (`muted`):** `#94A0B4` (~6.1:1 on `#191F29`)
- **Brand Accent:** `#4C8DFF` (Institutional Cobalt; `#0B0D11` dark ink on `#4C8DFF` buttons = 6.2:1 AA)
- **Semantic States:**
  - `BUY / YES`: `#22C58B` on `rgba(34, 197, 139, 0.12)`
  - `SELL / NO`: `#F06464` on `rgba(240, 100, 100, 0.12)`
  - `FRESH INSIDER`: `#F59E0B` on `rgba(245, 158, 11, 0.14)`

## 4. Typography (Google Fonts)
- **UI, Headings, Buttons, Market Questions:** `Inter` (`400, 500, 600, 700`, `-0.02em` heading tracking)
- **Numeric Data ONLY:** `JetBrains Mono` (`500, 600`, `font-variant-numeric: tabular-nums`) strictly for odds (`64¢`), deltas (`+12¢`), USD sizes (`$26,055`), scores, timestamps, and `0x…`/`UQ…` addresses.

## 5. Type Scale, Spacing & Radius
- **Type Scale:** `11px` uppercase label, `12px` mono metadata, `14px` control/input, `15px` market question (`Inter` 500), `20px` sheet heading (`Inter` 600), `24px` summary KPI.
- **Spacing Scale (4/8px):** `4px`, `8px`, `12px`, `16px`, `24px`.
- **Corner Radius:** `14px` outer containers/drawers, `10px` mobile signal cards/buttons/inputs, `6px` inline badges, `9999px` filter pills & live dot.

## 6. Section Order & Signature Idea
1. **Compact Sticky Header (`#12161D`):** Stroke-SVG radar emblem + `PolySignal` + live `#22C58B` stream pill + desktop/tablet pill nav + plan badge.
2. **3-Column Summary Bar:** `24h Signals`, `Largest Print`, `Fresh Insiders` in calm `#12161D` surface with `#232B38` hairlines.
3. **Filter & Search Row:** Clean `#191F29` search input + pill filters (`All`, `Insiders`, `Smart`, `Whales`, `Spikes`, `Sports`).
4. **Execution Tape & Inspector:** `10px`-radius cards on `375px` mobile; `1280px` 2-pane execution desk on `1024px+` desktop with a slim `3px` directional probability bar and `tabular-nums` odds/size alignment.
5. **Bottom Navigation Dock (`< 768px`):** 4 clean stroke-SVG tabs (`Feed`, `Watchlist`, `Filters`, `Pro`).
