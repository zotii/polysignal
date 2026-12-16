(() => {
  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  if (tg) {
    tg.ready();
    tg.expand();
  }

  const initData = tg ? tg.initData || "" : "";

  const state = {
    tab: "feed",
    kind: "ALL",
    includeSports: false,
    search: "",
    minUsd: 3000,
    alertsEnabled: true,
    plan: "free",
    signals: [],
    selectedId: null,
    overview: null,
    invoice: null,
  };

  async function api(path, options = {}) {
    const headers = {
      "Content-Type": "application/json",
      ...(initData ? { "X-Telegram-Init-Data": initData } : {}),
      ...(options.headers || {}),
    };
    const resp = await fetch(path, { ...options, headers });
    const data = await resp.json().catch(() => ({}));
    if (!resp.ok) {
      throw new Error(data.error || `Request failed (${resp.status})`);
    }
    return data;
  }

  function esc(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function fmtUsd(val) {
    const num = Number(val || 0);
    if (num >= 1000) return `$${Math.round(num).toLocaleString("en-US")}`;
    return `$${num.toFixed(0)}`;
  }

  function fmtCompactUsd(val) {
    const num = Number(val || 0);
    if (num >= 1000) return `$${(num / 1000).toFixed(1)}K`;
    return `$${num.toFixed(0)}`;
  }

  function timeAgo(ts) {
    const diff = Math.max(0, Math.floor(Date.now() / 1000 - Number(ts || 0)));
    if (diff < 60) return `${diff}s ago`;
    if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
    if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
    return `${Math.floor(diff / 86400)}d ago`;
  }

  function kindLabel(kind) {
    switch (kind) {
      case "FRESH_INSIDER":
        return "INSIDER";
      case "SMART_WALLET":
        return "SMART";
      case "CONVICTION_WHALE":
        return "WHALE";
      case "ODDS_SPIKE":
        return "SPIKE";
      default:
        return kind;
    }
  }

  function renderLedMeter(severity, isHot) {
    const litCount = Math.max(1, Math.min(5, Math.round((Number(severity || 60) - 55) / 9)));
    let bars = "";
    for (let i = 1; i <= 5; i += 1) {
      let cls = "led-bar";
      if (i <= litCount) {
        cls += isHot && i >= 4 ? " is-hot" : " is-lit";
      }
      bars += `<span class="${cls}"></span>`;
    }
    return `<span class="led-meter" title="Conviction ${severity}/99" aria-label="Score ${severity} of 99">${bars}</span>`;
  }

  function renderRuler(price, prevPrice, isAccent) {
    const p = Math.max(1, Math.min(99, price * 100));
    let spanHtml = "";
    if (prevPrice !== null && prevPrice !== undefined) {
      const p0 = Math.max(1, Math.min(99, prevPrice * 100));
      const left = Math.min(p0, p);
      const width = Math.max(2, Math.abs(p - p0));
      spanHtml = `<div class="ruler-span" style="left:${left.toFixed(1)}%;width:${width.toFixed(1)}%"></div>`;
    }
    const pinClass = isAccent ? "ruler-pin is-accent" : "ruler-pin";
    return `
      <div class="ruler-wrap" aria-label="Probability ${p.toFixed(1)} cents">
        <span class="ruler-cap">0</span>
        <div class="ruler-track">
          <div class="ruler-mid"></div>
          ${spanHtml}
          <div class="${pinClass}" style="left:${p.toFixed(1)}%"></div>
        </div>
        <span class="ruler-cap">100</span>
      </div>
    `;
  }

  function renderSignals() {
    const container = document.getElementById("signal-tape");
    if (!state.signals.length) {
      container.innerHTML = `<div class="empty-state">No signals match your current filters. Try toggling SPORTS or lowering Min Bet.</div>`;
      return;
    }
    container.innerHTML = state.signals
      .map((s) => {
        const isSelected = state.selectedId === s.id;
        const isAccent = s.kind === "FRESH_INSIDER" || s.kind === "ODDS_SPIKE";
        const currOdds = `${(s.price * 100).toFixed(0)}c`;
        const subMetric =
          s.notional_usdc > 0
            ? fmtCompactUsd(s.notional_usdc)
            : s.previous_price !== null && s.previous_price !== undefined
              ? `${((s.price - s.previous_price) * 100).toFixed(0) >= 0 ? "+" : ""}${((s.price - s.previous_price) * 100).toFixed(0)}c`
              : "SPIKE";

        return `
          <article class="signal-row ${isSelected ? "is-selected" : ""}" data-id="${s.id}" tabindex="0">
            <div class="row-main">
              <div class="row-badges">
                <span class="kind-tag kind-${esc(s.kind)}">${kindLabel(s.kind)}</span>
                ${renderLedMeter(s.severity, isAccent)}
                <span class="mono-meta">${s.severity}/99</span>
                <span class="mono-meta">• ${timeAgo(s.detected_at)}</span>
              </div>
              <h3 class="row-title">${esc(s.market_title)}</h3>
              ${renderRuler(s.price, s.previous_price, isAccent)}
            </div>
            <div class="row-readout">
              <span class="readout-odds ${isAccent ? "is-accent" : ""}">${currOdds}</span>
              <span class="dir-chip">${esc(s.side)} ${esc(s.outcome)}</span>
              <span class="readout-sub">${subMetric}</span>
            </div>
          </article>
        `;
      })
      .join("");
  }

  function openDetail(sigId) {
    const sig = state.signals.find((x) => x.id === sigId);
    if (!sig) return;
    state.selectedId = sigId;
    renderSignals();

    const panel = document.getElementById("detail-panel");
    const empty = document.getElementById("detail-empty");
    const content = document.getElementById("detail-content");
    const backdrop = document.getElementById("drawer-backdrop");

    empty.hidden = true;
    content.hidden = false;
    panel.classList.add("is-open");
    if (window.innerWidth < 1024) {
      backdrop.hidden = false;
    }

    const oddsVal =
      sig.previous_price !== null && sig.previous_price !== undefined
        ? `${(sig.previous_price * 100).toFixed(1)}c -> ${(sig.price * 100).toFixed(1)}c`
        : `${(sig.price * 100).toFixed(1)}c`;

    const walletHtml = sig.wallet
      ? `<a href="${esc(sig.wallet_profile_url)}" target="_blank" rel="noopener">${esc(sig.wallet_label)}</a>`
      : esc(sig.wallet_label || "Orderbook Velocity");

    const reasonsHtml = (sig.reason_lines || [])
      .map((r) => `<li>&gt; ${esc(r)}</li>`)
      .join("");

    content.innerHTML = `
      <div class="drawer-sticky-head">
        <div class="drawer-grab" aria-hidden="true"></div>
        <div class="detail-header">
          <div>
            <span class="kind-tag kind-${esc(sig.kind)}">${kindLabel(sig.kind)}</span>
            <span class="mono-meta" style="margin-left:8px;">#${sig.id} • SCORE ${sig.severity}/99</span>
          </div>
          <button class="close-drawer-btn" id="close-drawer-btn">CLOSE</button>
        </div>
      </div>
      <h3 class="row-title" style="font-size:18px;">${esc(sig.market_title)}</h3>
      ${renderRuler(sig.price, sig.previous_price, sig.kind === "FRESH_INSIDER" || sig.kind === "ODDS_SPIKE")}
      <div class="detail-grid">
        <div class="detail-cell">
          <span class="micro-label">ACTION</span>
          <span class="detail-val">${esc(sig.side)} ${esc(sig.outcome)}</span>
        </div>
        <div class="detail-cell">
          <span class="micro-label">ODDS</span>
          <span class="detail-val">${oddsVal}</span>
        </div>
        <div class="detail-cell">
          <span class="micro-label">SIZE</span>
          <span class="detail-val">${sig.notional_usdc > 0 ? fmtUsd(sig.notional_usdc) : "SPIKE"}</span>
        </div>
        <div class="detail-cell">
          <span class="micro-label">WALLET</span>
          <span class="detail-val">${walletHtml}</span>
        </div>
      </div>
      <ul class="reason-list">${reasonsHtml}</ul>
      <div class="detail-actions">
        <a class="btn-primary" href="${esc(sig.polymarket_url)}" target="_blank" rel="noopener">OPEN POLYMARKET</a>
        <button class="btn-secondary" id="watch-from-detail-btn" data-slug="${esc(sig.event_slug || sig.market_slug)}">+ WATCHLIST</button>
        <button class="btn-secondary" id="render-card-btn" data-id="${sig.id}">PNG RECEIPT CARD</button>
      </div>
      <div id="card-preview-slot"></div>
    `;

    document.getElementById("close-drawer-btn").addEventListener("click", closeDetail);
    document.getElementById("render-card-btn").addEventListener("click", () => {
      const slot = document.getElementById("card-preview-slot");
      slot.innerHTML = `<img class="card-preview-img" src="/api/signals/${sig.id}/card.png?t=${Date.now()}" alt="PolySignal PNG Receipt Card" />`;
    });
    document.getElementById("watch-from-detail-btn").addEventListener("click", async (ev) => {
      const btn = ev.currentTarget;
      btn.disabled = true;
      try {
        await api("/api/watchlist", {
          method: "POST",
          body: JSON.stringify({ query: btn.dataset.slug }),
        });
        btn.textContent = "WATCHING";
      } catch (err) {
        btn.textContent = err.message.slice(0, 28);
      }
    });
  }

  function closeDetail() {
    document.getElementById("detail-panel").classList.remove("is-open");
    document.getElementById("drawer-backdrop").hidden = true;
  }

  async function loadOverview() {
    const data = await api("/api/overview");
    state.overview = data;
    state.plan = data.user.plan || "free";
    state.minUsd = Number(data.user.min_usd || 3000);
    state.includeSports = Boolean(data.user.include_sports);
    state.alertsEnabled = Boolean(data.user.alerts_enabled);

    document.getElementById("kpi-total").textContent = String(data.metrics.total ?? 0);
    document.getElementById("kpi-top-bet").textContent = fmtUsd(data.metrics.top_bet ?? 0);
    document.getElementById("kpi-insiders").textContent = String(data.metrics.insiders ?? 0);
    document.getElementById("streams-count").textContent =
      data.streams_count > 0 ? `LIVE • ${data.streams_count}` : "LIVE";

    const isPro =
      (state.plan === "pro" || state.plan === "server") &&
      Number(data.user.expires_at || 0) > Date.now() / 1000;
    const label = isPro ? state.plan.toUpperCase() : "FREE";
    const pill = document.getElementById("plan-pill");
    pill.textContent = label;
    pill.classList.toggle("is-pro", isPro);
    document.getElementById("pro-plan-status").textContent = `CURRENT: ${label}`;

    syncFilterControls();
  }

  function syncFilterControls() {
    const sportsQuick = document.getElementById("sports-toggle");
    sportsQuick.setAttribute("aria-pressed", String(state.includeSports));

    const filterSports = document.getElementById("filter-sports-btn");
    filterSports.setAttribute("aria-pressed", String(state.includeSports));
    filterSports.textContent = state.includeSports ? "ON" : "OFF";

    const filterAlerts = document.getElementById("filter-alerts-btn");
    filterAlerts.setAttribute("aria-pressed", String(state.alertsEnabled));
    filterAlerts.textContent = state.alertsEnabled ? "ON" : "OFF";

    document.querySelectorAll("#min-bet-group .seg-btn").forEach((btn) => {
      btn.classList.toggle("is-active", Number(btn.dataset.usd) === state.minUsd);
    });
  }

  async function loadSignals() {
    const params = new URLSearchParams({
      kind: state.kind,
      sports: state.includeSports ? "1" : "0",
      q: state.search,
      limit: "40",
    });
    const data = await api(`/api/signals?${params.toString()}`);
    state.signals = data.signals || [];
    renderSignals();
  }

  async function loadWatchlist() {
    const data = await api("/api/watchlist");
    const items = data.items || [];
    const limit = state.plan === "pro" || state.plan === "server" ? 20 : 1;
    document.getElementById("watch-quota").textContent = `${items.length} / ${limit} SLOTS`;
    const list = document.getElementById("watch-list");
    if (!items.length) {
      list.innerHTML = `<div class="empty-state">No markets watched yet. Paste any Polymarket URL above.</div>`;
      return;
    }
    list.innerHTML = items
      .map(
        (w) => `
      <div class="watch-item">
        <div>
          <div class="setting-title">${esc(w.question)}</div>
          <div class="mono-meta">${esc(w.slug)}</div>
        </div>
        <button class="btn-mini unwatch-btn" data-slug="${esc(w.slug)}">REMOVE</button>
      </div>`
      )
      .join("");
  }

  function switchTab(tab) {
    state.tab = tab;
    closeDetail();
    document.querySelectorAll(".tab-view").forEach((el) => {
      el.classList.toggle("is-active", el.id === `tab-${tab}`);
    });
    document.querySelectorAll(".nav-btn, .dock-btn").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.tab === tab);
    });
    document.getElementById("search-row").hidden = tab !== "feed";
    if (tab === "watchlist") loadWatchlist().catch(() => {});
  }

  document.querySelectorAll(".nav-btn, .dock-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  document.querySelectorAll(".kind-tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.kind = btn.dataset.kind;
      document.querySelectorAll(".kind-tab").forEach((b) => b.classList.remove("is-active"));
      btn.classList.add("is-active");
      loadSignals().catch(() => {});
    });
  });

  let searchTimer = null;
  const searchInput = document.getElementById("search-input");
  const clearSearchBtn = document.getElementById("clear-search-btn");
  searchInput.addEventListener("input", () => {
    state.search = searchInput.value;
    clearSearchBtn.hidden = !state.search;
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => loadSignals().catch(() => {}), 200);
  });
  clearSearchBtn.addEventListener("click", () => {
    searchInput.value = "";
    state.search = "";
    clearSearchBtn.hidden = true;
    loadSignals().catch(() => {});
  });

  async function saveFilterPatch(patch) {
    const res = await api("/api/filters", { method: "POST", body: JSON.stringify(patch) });
    state.minUsd = Number(res.min_usd);
    state.includeSports = Boolean(res.include_sports);
    state.alertsEnabled = Boolean(res.alerts_enabled);
    syncFilterControls();
    await loadSignals();
  }

  document.getElementById("sports-toggle").addEventListener("click", () => {
    saveFilterPatch({ include_sports: !state.includeSports }).catch(() => {});
  });
  document.getElementById("filter-sports-btn").addEventListener("click", () => {
    saveFilterPatch({ include_sports: !state.includeSports }).catch(() => {});
  });
  document.getElementById("filter-alerts-btn").addEventListener("click", () => {
    saveFilterPatch({ alerts_enabled: !state.alertsEnabled }).catch(() => {});
  });
  document.querySelectorAll("#min-bet-group .seg-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      saveFilterPatch({ min_usd: Number(btn.dataset.usd) }).catch(() => {});
    });
  });

  document.getElementById("signal-tape").addEventListener("click", (ev) => {
    const row = ev.target.closest(".signal-row");
    if (row) openDetail(Number(row.dataset.id));
  });
  document.getElementById("drawer-backdrop").addEventListener("click", closeDetail);
  window.addEventListener("resize", () => {
    if (window.innerWidth >= 1024) {
      document.getElementById("drawer-backdrop").hidden = true;
    }
  });

  document.getElementById("watch-form").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const input = document.getElementById("watch-input");
    const status = document.getElementById("watch-status");
    status.hidden = true;
    try {
      await api("/api/watchlist", { method: "POST", body: JSON.stringify({ query: input.value }) });
      input.value = "";
      await loadWatchlist();
    } catch (err) {
      status.textContent = err.message;
      status.hidden = false;
    }
  });

  document.getElementById("watch-list").addEventListener("click", async (ev) => {
    const btn = ev.target.closest(".unwatch-btn");
    if (!btn) return;
    await api(`/api/watchlist/${encodeURIComponent(btn.dataset.slug)}`, { method: "DELETE" });
    await loadWatchlist();
  });

  document.querySelectorAll(".buy-tier-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const inv = await api("/api/invoices", {
        method: "POST",
        body: JSON.stringify({ tier: btn.dataset.tier }),
      });
      state.invoice = inv;
      document.getElementById("invoice-box").hidden = false;
      document.getElementById("inv-title").textContent = `INVOICE #${inv.invoice_id} (${inv.plan.toUpperCase()})`;
      document.getElementById("inv-amount").textContent = `$${Number(inv.amount_usdc).toFixed(2)}`;
      document.getElementById("inv-memo").textContent = inv.memo;

      const hasTon = Boolean(inv.ton_address);
      const hasPoly = Boolean(inv.polygon_address);
      document.getElementById("rail-ton").hidden = !hasTon;
      document.getElementById("rail-poly").hidden = !hasPoly;
      document.getElementById("rail-unconfigured").hidden = hasTon || hasPoly;
      if (hasTon) {
        document.getElementById("inv-ton-addr").textContent = inv.ton_address;
        document.getElementById("open-ton-wallet-btn").href =
          `ton://transfer/${encodeURIComponent(inv.ton_address)}?text=${encodeURIComponent(inv.memo)}`;
      }
      if (hasPoly) document.getElementById("inv-poly-addr").textContent = inv.polygon_address;
      document.getElementById("inv-status").hidden = true;
    });
  });

  document.querySelectorAll(".copy-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const target = document.getElementById(btn.dataset.copy);
      if (target) {
        await navigator.clipboard.writeText(target.textContent || "");
        const prev = btn.textContent;
        btn.textContent = "COPIED";
        setTimeout(() => (btn.textContent = prev), 1200);
      }
    });
  });

  async function verifyCurrentInvoice(method, txHash = "") {
    if (!state.invoice) return;
    const status = document.getElementById("inv-status");
    status.hidden = false;
    status.textContent = "Checking blockchain confirmation...";
    try {
      const res = await api(`/api/invoices/${state.invoice.invoice_id}/verify`, {
        method: "POST",
        body: JSON.stringify({ method, tx_hash: txHash }),
      });
      status.textContent = `Verified (${res.asset})! Plan ${res.plan.toUpperCase()} activated.`;
      await loadOverview();
    } catch (err) {
      status.textContent = err.message;
    }
  }

  document.getElementById("verify-ton-btn").addEventListener("click", () => {
    verifyCurrentInvoice("ton");
  });
  document.getElementById("verify-poly-btn").addEventListener("click", () => {
    verifyCurrentInvoice("polygon", document.getElementById("poly-tx-input").value);
  });

  (async () => {
    await loadOverview();
    await loadSignals();
    setInterval(() => {
      if (state.tab === "feed") {
        loadOverview().catch(() => {});
        loadSignals().catch(() => {});
      }
    }, 15000);
  })();
})();
