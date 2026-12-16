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

  function timeAgo(ts) {
    const diff = Math.max(0, Math.floor(Date.now() / 1000 - Number(ts || 0)));
    if (diff < 60) return `${diff}s ago`;
    if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
    if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
    return `${Math.floor(diff / 86400)}d ago`;
  }

  function kindMeta(kind) {
    switch (kind) {
      case "FRESH_INSIDER":
        return { label: "Insider", cls: "type-FRESH_INSIDER" };
      case "SMART_WALLET":
        return { label: "Smart Money", cls: "type-SMART_WALLET" };
      case "CONVICTION_WHALE":
        return { label: "Whale", cls: "type-CONVICTION_WHALE" };
      case "ODDS_SPIKE":
        return { label: "Odds Spike", cls: "type-ODDS_SPIKE" };
      default:
        return { label: kind, cls: "type-ODDS_SPIKE" };
    }
  }

  function renderProbBar(price, isBuy) {
    const pct = Math.max(2, Math.min(98, price * 100));
    return `
      <div class="prob-bar-track" aria-label="Probability ${pct.toFixed(0)} percent">
        <div class="prob-bar-fill ${isBuy ? "is-buy" : "is-sell"}" style="width:${pct.toFixed(1)}%"></div>
      </div>
    `;
  }

  function renderSignals() {
    const container = document.getElementById("signal-tape");
    if (!state.signals.length) {
      container.innerHTML = `<div class="empty-state">No signals match your current filters. Try toggling Sports or lowering Min Size.</div>`;
      return;
    }
    container.innerHTML = state.signals
      .map((s) => {
        const isSelected = state.selectedId === s.id;
        const meta = kindMeta(s.kind);
        const isBuy = String(s.side || "").toUpperCase() === "BUY";
        const oddsStr =
          s.previous_price !== null && s.previous_price !== undefined
            ? `${(s.previous_price * 100).toFixed(1)}¢ → ${(s.price * 100).toFixed(1)}¢`
            : `${(s.price * 100).toFixed(1)}¢`;

        let rightMetric = "";
        if (s.notional_usdc > 0) {
          rightMetric = `<span class="size-text mono">${fmtUsd(s.notional_usdc)}</span>`;
        } else if (s.previous_price !== null && s.previous_price !== undefined) {
          const diffC = (s.price - s.previous_price) * 100;
          rightMetric = `<span class="size-text mono ${diffC >= 0 ? "delta-buy" : "delta-sell"}">${diffC >= 0 ? "+" : ""}${diffC.toFixed(1)}¢</span>`;
        }

        return `
          <article class="signal-row ${isSelected ? "is-selected" : ""}" data-id="${s.id}" tabindex="0">
            <div class="row-top">
              <div class="row-badges">
                <span class="type-badge ${meta.cls}">${meta.label}</span>
                <span class="meta-text mono">Score ${s.severity}</span>
                ${s.wallet ? `<span class="meta-text mono">· ${esc(s.wallet_label)}</span>` : ""}
              </div>
              <span class="meta-text mono">${timeAgo(s.detected_at)}</span>
            </div>
            <h3 class="row-title">${esc(s.market_title)}</h3>
            <div class="row-exec">
              <div class="exec-left">
                <span class="side-pill ${isBuy ? "is-buy" : "is-sell"}">${esc(s.side)} ${esc(s.outcome)}</span>
                <span class="odds-text mono">${oddsStr}</span>
              </div>
              ${rightMetric}
            </div>
            ${renderProbBar(s.price, isBuy)}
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

    const meta = kindMeta(sig.kind);
    const isBuy = String(sig.side || "").toUpperCase() === "BUY";
    const oddsVal =
      sig.previous_price !== null && sig.previous_price !== undefined
        ? `${(sig.previous_price * 100).toFixed(1)}¢ → ${(sig.price * 100).toFixed(1)}¢`
        : `${(sig.price * 100).toFixed(1)}¢`;

    const walletHtml = sig.wallet
      ? `<a href="${esc(sig.wallet_profile_url)}" target="_blank" rel="noopener">${esc(sig.wallet_label)}</a>`
      : esc(sig.wallet_label || "Orderbook Velocity");

    const reasonsHtml = (sig.reason_lines || [])
      .map((r) => `<li>${esc(r)}</li>`)
      .join("");

    content.innerHTML = `
      <div class="drawer-sticky-head">
        <div class="drawer-grab" aria-hidden="true"></div>
        <div class="detail-header">
          <div class="row-badges">
            <span class="type-badge ${meta.cls}">${meta.label}</span>
            <span class="meta-text mono">#${sig.id} · Score ${sig.severity}/99</span>
          </div>
          <button class="close-drawer-btn" id="close-drawer-btn">Close</button>
        </div>
      </div>
      <h3 class="detail-title">${esc(sig.market_title)}</h3>
      ${renderProbBar(sig.price, isBuy)}
      <div class="detail-grid">
        <div class="detail-cell">
          <span class="cell-label">Action</span>
          <span class="detail-val mono">${esc(sig.side)} ${esc(sig.outcome)}</span>
        </div>
        <div class="detail-cell">
          <span class="cell-label">Odds</span>
          <span class="detail-val mono">${oddsVal}</span>
        </div>
        <div class="detail-cell">
          <span class="cell-label">Position Size</span>
          <span class="detail-val mono">${sig.notional_usdc > 0 ? fmtUsd(sig.notional_usdc) : "Orderbook Spike"}</span>
        </div>
        <div class="detail-cell">
          <span class="cell-label">Wallet</span>
          <span class="detail-val mono">${walletHtml}</span>
        </div>
      </div>
      <ul class="reason-list">${reasonsHtml}</ul>
      <div class="detail-actions">
        <a class="btn-primary" href="${esc(sig.polymarket_url)}" target="_blank" rel="noopener">Open on Polymarket</a>
        <button class="btn-secondary" id="watch-from-detail-btn" data-slug="${esc(sig.event_slug || sig.market_slug)}">+ Watchlist</button>
        <button class="btn-secondary" id="render-card-btn" data-id="${sig.id}">PNG Receipt Card</button>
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
        btn.textContent = "Watching";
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
      data.streams_count > 0 ? `Live · ${data.streams_count}` : "Live";

    const isPro =
      (state.plan === "pro" || state.plan === "server") &&
      Number(data.user.expires_at || 0) > Date.now() / 1000;
    const label = isPro ? state.plan.toUpperCase() : "Free";
    const pill = document.getElementById("plan-pill");
    pill.textContent = label;
    pill.classList.toggle("is-pro", isPro);
    document.getElementById("pro-plan-status").textContent = `Current: ${label}`;

    syncFilterControls();
  }

  function syncFilterControls() {
    const sportsQuick = document.getElementById("sports-toggle");
    sportsQuick.setAttribute("aria-pressed", String(state.includeSports));

    const filterSports = document.getElementById("filter-sports-btn");
    filterSports.setAttribute("aria-pressed", String(state.includeSports));
    filterSports.textContent = state.includeSports ? "On" : "Off";

    const filterAlerts = document.getElementById("filter-alerts-btn");
    filterAlerts.setAttribute("aria-pressed", String(state.alertsEnabled));
    filterAlerts.textContent = state.alertsEnabled ? "On" : "Off";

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
    document.getElementById("watch-quota").textContent = `${items.length} / ${limit} slots`;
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
          <div class="meta-text mono">${esc(w.slug)}</div>
        </div>
        <button class="btn-mini unwatch-btn" data-slug="${esc(w.slug)}">Remove</button>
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
    document.querySelectorAll(".nav-pill, .dock-btn").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.tab === tab);
    });
    if (tab === "watchlist") loadWatchlist().catch(() => {});
  }

  document.querySelectorAll(".nav-pill, .dock-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  document.querySelectorAll(".kind-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.kind = btn.dataset.kind;
      document.querySelectorAll(".kind-pill").forEach((b) => b.classList.remove("is-active"));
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
      document.getElementById("inv-title").textContent = `Invoice #${inv.invoice_id} (${inv.plan.toUpperCase()})`;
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
        btn.textContent = "Copied";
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
