(() => {
  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  if (tg) {
    tg.ready();
    tg.expand();
    try {
      tg.setHeaderColor?.("#1b1b1f");
      tg.setBackgroundColor?.("#141416");
    } catch (_) {}
  }

  const initData = tg ? tg.initData || "" : "";
  const QUICK_USD_STEPS = [0, 2000, 5000, 10000];

  const I18N = {
    en: {
      lang_code: "EN",
      nav_feed: "Feed",
      nav_watchlist: "Watchlist",
      nav_filters: "Filters",
      nav_pro: "Pro",
      dock_feed: "Feed",
      dock_watchlist: "Watchlist",
      dock_filters: "Filters",
      dock_pro: "Pro",
      live: "Live",
      plan_free: "Free",
      kpi_total: "24h Signals",
      kpi_top_bet: "Largest Print",
      kpi_insiders: "Fresh Insiders",
      search_placeholder: "Search market, slug, or wallet...",
      kind_all: "All",
      kind_insiders: "Insiders",
      kind_smart: "Smart",
      kind_whales: "Whales",
      kind_spikes: "Spikes",
      sports_label: "Sports",
      kbd_hint: "J / K select · Enter open market",
      loading_flow: "Loading live Polymarket flow...",
      empty_signals: "No signals match your current filters. Try toggling Sports or lowering Min Size.",
      inspector_title: "Signal Inspector",
      inspector_empty: "Select any print on the feed to inspect wallet history, price shift, and generate a PNG receipt card.",
      watch_eyebrow: "Custom Monitoring",
      watch_title: "Market Watchlist",
      watch_placeholder: "Paste Polymarket event URL or slug...",
      watch_add_btn: "Add Watch",
      watch_empty: "No markets watched yet. Paste any Polymarket URL above.",
      watch_slots: "{used} / {limit} slots",
      wallet_watch_eyebrow: "Wallet Radar",
      wallet_watch_title: "Tracked Wallets",
      wallet_watch_empty: "No wallets followed yet. Open any signal and tap Follow Wallet.",
      remove: "Remove",
      filters_eyebrow: "Alert Thresholds",
      filters_title: "Feed & Notification Filters",
      lang_title: "Interface Language",
      lang_desc: "Switch terminal and alert language between English, Ukrainian, and Russian.",
      min_bet_title: "Minimum Position Size",
      min_bet_desc: "Hide whale and smart-money fills smaller than this USD amount.",
      sports_filter_title: "Include Sports & Esports",
      sports_filter_desc: "Show NBA, CS2, UFC, and soccer fills alongside politics, macro, and crypto.",
      alerts_filter_title: "Instant DM Alerts",
      alerts_filter_desc: "Deliver real-time (<2s) Telegram alerts directly to your bot chat on Pro/Server plans.",
      alerts_pro_required: "Instant DM alerts require a Pro or Server pass.",
      on: "On",
      off: "Off",
      pro_eyebrow: "Zero-KYC Crypto Checkout",
      pro_title: "Instant <2s Alerts",
      current_plan: "Current: {plan}",
      per_7d: "/ 7d",
      per_30d: "/ 30d",
      tier_weekly_name: "Starter Pass",
      tier_weekly_desc: "Instant DM alerts, 20 watchlists, and unlimited PNG receipt cards for 7 days.",
      tier_weekly_btn: "Select 7-Day Pass",
      tier_monthly_name: "Pro Monthly",
      tier_monthly_desc: "Full real-time insider + odds-spike feed, 20 watchlists, and custom USD filters.",
      tier_monthly_btn: "Select Pro Monthly",
      tier_server_name: "Discord Server",
      tier_server_desc: "Stream live PolySignal embeds straight into your crypto or betting Discord server.",
      tier_server_btn: "Select Server License",
      invoice_title: "Invoice #{id} ({plan})",
      rail_ton_title: "Telegram Wallet / TON Space (USDT or TON)",
      required_comment: "Required Comment",
      copy_btn: "Copy",
      copied_btn: "Copied",
      open_ton_wallet: "Open in TON Wallet",
      verify_ton_btn: "Verify TON Payment",
      rail_poly_title: "Polygon (USDC / USDC.e)",
      poly_tx_placeholder: "0x Polygon tx hash...",
      verify_poly_btn: "Verify TX",
      rail_unconfigured: "Merchant wallet address is not configured in .env yet.",
      badge_FRESH_INSIDER: "Insider",
      badge_SMART_WALLET: "Smart Money",
      badge_CONVICTION_WHALE: "Whale",
      badge_ODDS_SPIKE: "Odds Spike",
      score_short: "Score {score}",
      score_full: "#{id} · Score {score}/99",
      close: "Close",
      action_lbl: "Action",
      odds_lbl: "Odds",
      size_lbl: "Position Size",
      wallet_lbl: "Wallet",
      now_price: "now {p}",
      wallet_pro_locked: "Insider Pro",
      unlock_wallet_cta: "Unlock with Pro",
      orderbook_spike: "Orderbook Spike",
      orderbook_velocity: "Orderbook Velocity",
      open_polymarket: "Open on Polymarket",
      trade_now: "Open market on Polymarket",
      add_watch_btn: "+ Watchlist",
      watching_btn: "Watching",
      follow_wallet_btn: "Follow Wallet",
      following_wallet_btn: "Following",
      share_btn: "Share",
      png_card_btn: "PNG Receipt Card",
      card_generating: "Generating PNG receipt card...",
      card_error: "Could not render PNG card.",
      checking_tx: "Checking blockchain confirmation...",
      waiting_ton_auto: "Waiting for TON transfer... Checking automatically.",
      verified_ok: "Verified ({asset})! Plan {plan} activated.",
      upgrade_cta: "Upgrade Pro",
      ago_s: "{n}s ago",
      ago_m: "{n}m ago",
      ago_h: "{n}h ago",
      ago_d: "{n}d ago",
      load_failed: "Could not connect to server (cold start or network error).",
      retry_btn: "Retry",
    },
    uk: {
      lang_code: "УКР",
      nav_feed: "Стрічка",
      nav_watchlist: "Обране",
      nav_filters: "Фільтри",
      nav_pro: "Pro",
      dock_feed: "Стрічка",
      dock_watchlist: "Обране",
      dock_filters: "Фільтри",
      dock_pro: "Pro",
      live: "Онлайн",
      plan_free: "Free",
      kpi_total: "Сигнали 24г",
      kpi_top_bet: "Макс. угода",
      kpi_insiders: "Інсайдери",
      search_placeholder: "Пошук ринку, slug або гаманця...",
      kind_all: "Усі",
      kind_insiders: "Інсайдери",
      kind_smart: "Смарт",
      kind_whales: "Кити",
      kind_spikes: "Стрибки",
      sports_label: "Спорт",
      kbd_hint: "J / K вибір · Enter відкрити ринок",
      loading_flow: "Завантаження живого потоку Polymarket...",
      empty_signals: "За цими фільтрами сигналів немає. Спробуйте увімкнути Спорт або зменшити мін. суму.",
      inspector_title: "Інспектор сигналу",
      inspector_empty: "Оберіть будь-який запис у стрічці, щоб перевірити історію гаманця, рух коефіцієнтів і згенерувати PNG-картку.",
      watch_eyebrow: "Персональний моніторинг",
      watch_title: "Обрані ринки",
      watch_placeholder: "Вставте посилання на подію Polymarket або slug...",
      watch_add_btn: "Додати",
      watch_empty: "Список обраного порожній. Вставте посилання Polymarket вище.",
      watch_slots: "{used} / {limit} слотів",
      wallet_watch_eyebrow: "Радар гаманців",
      wallet_watch_title: "Відстежувані гаманці",
      wallet_watch_empty: "Ще немає відстежуваних гаманців. Відкрийте сигнал і натисніть Стежити.",
      remove: "Видалити",
      filters_eyebrow: "Пороги сповіщень",
      filters_title: "Фільтри стрічки та бота",
      lang_title: "Мова інтерфейсу",
      lang_desc: "Перемикання мови термінала та сповіщень між англійською, українською та російською.",
      min_bet_title: "Мінімальний розмір угоди",
      min_bet_desc: "Приховувати угоди китів та смарт-гаманців, менші за цю суму в USD.",
      sports_filter_title: "Показувати Спорт та Кіберспорт",
      sports_filter_desc: "Відображати NBA, CS2, UFC і футбол разом із політикою, макро та крипто.",
      alerts_filter_title: "Миттєві сповіщення в DM",
      alerts_filter_desc: "Надсилати алерти в реальному часі (<2с) у чат бота на тарифах Pro / Server.",
      alerts_pro_required: "Миттєві сповіщення в DM доступні на тарифах Pro або Server.",
      on: "Увімк",
      off: "Вимк",
      pro_eyebrow: "Оплата без KYC",
      pro_title: "Миттєві алерти <2с",
      current_plan: "Тариф: {plan}",
      per_7d: "/ 7д",
      per_30d: "/ 30д",
      tier_weekly_name: "Стартовий",
      tier_weekly_desc: "Миттєві алерти в DM, 20 слотів обраного та безлімітні PNG-картки на 7 днів.",
      tier_weekly_btn: "Обрати на 7 днів",
      tier_monthly_name: "Pro Місяць",
      tier_monthly_desc: "Повний потік інсайдерів і стрибків коефіцієнтів у реальному часі, 20 слотів і фільтри.",
      tier_monthly_btn: "Обрати Pro Місяць",
      tier_server_name: "Discord Сервер",
      tier_server_desc: "Транслюйте живі сигнали PolySignal прямо у ваш крипто- або беттінг-сервер Discord.",
      tier_server_btn: "Обрати ліцензію",
      invoice_title: "Рахунок #{id} ({plan})",
      rail_ton_title: "Telegram Wallet / TON Space (USDT або TON)",
      required_comment: "Обов'язковий коментар",
      copy_btn: "Копія",
      copied_btn: "Скопійовано",
      open_ton_wallet: "Відкрити TON Wallet",
      verify_ton_btn: "Перевірити оплату TON",
      rail_poly_title: "Polygon (USDC / USDC.e)",
      poly_tx_placeholder: "0x хеш транзакції Polygon...",
      verify_poly_btn: "Перевірити TX",
      rail_unconfigured: "Адреса гаманця ще не налаштована в .env.",
      badge_FRESH_INSIDER: "Інсайдер",
      badge_SMART_WALLET: "Смарт-гаманець",
      badge_CONVICTION_WHALE: "Кит",
      badge_ODDS_SPIKE: "Стрибок",
      score_short: "Бал {score}",
      score_full: "#{id} · Бал {score}/99",
      close: "Закрити",
      action_lbl: "Дія",
      odds_lbl: "Коефіцієнт",
      size_lbl: "Розмір угоди",
      wallet_lbl: "Гаманець",
      now_price: "зараз {p}",
      wallet_pro_locked: "Інсайдер Pro",
      unlock_wallet_cta: "Відкрити з Pro",
      orderbook_spike: "Стрибок стакану",
      orderbook_velocity: "Швидкість стакану",
      open_polymarket: "Відкрити на Polymarket",
      trade_now: "Відкрити ринок на Polymarket",
      add_watch_btn: "+ В обране",
      watching_btn: "В обраному",
      follow_wallet_btn: "Стежити за гаманцем",
      following_wallet_btn: "Стежите",
      share_btn: "Поділитися",
      png_card_btn: "PNG-картка",
      card_generating: "Генерація PNG-картки...",
      card_error: "Не вдалося згенерувати PNG-картку.",
      checking_tx: "Перевірка підтвердження в блокчейні...",
      waiting_ton_auto: "Очікуємо переказ TON... Перевіряємо автоматично.",
      verified_ok: "Підтверджено ({asset})! Тариф {plan} активовано.",
      upgrade_cta: "Оформити Pro",
      ago_s: "{n}с тому",
      ago_m: "{n}хв тому",
      ago_h: "{n}год тому",
      ago_d: "{n}д тому",
      load_failed: "Не вдалося завантажити дані (холодний старт або помилка мережі).",
      retry_btn: "Повторити",
    },
    ru: {
      lang_code: "РУС",
      nav_feed: "Лента",
      nav_watchlist: "Избранное",
      nav_filters: "Фильтры",
      nav_pro: "Pro",
      dock_feed: "Лента",
      dock_watchlist: "Избранное",
      dock_filters: "Фильтры",
      dock_pro: "Pro",
      live: "Онлайн",
      plan_free: "Free",
      kpi_total: "Сигналы 24ч",
      kpi_top_bet: "Макс. сделка",
      kpi_insiders: "Инсайдеры",
      search_placeholder: "Поиск рынка, slug или кошелька...",
      kind_all: "Все",
      kind_insiders: "Инсайдеры",
      kind_smart: "Смарт",
      kind_whales: "Киты",
      kind_spikes: "Скачки",
      sports_label: "Спорт",
      kbd_hint: "J / K выбор · Enter открыть рынок",
      loading_flow: "Загрузка живого потока Polymarket...",
      empty_signals: "По текущим фильтрам сигналов нет. Попробуйте включить Спорт или снизить мин. сумму.",
      inspector_title: "Инспектор сигнала",
      inspector_empty: "Выберите любую сделку в ленте, чтобы изучить историю кошелька, сдвиг цены и создать PNG-карточку.",
      watch_eyebrow: "Персональный мониторинг",
      watch_title: "Избранные рынки",
      watch_placeholder: "Вставьте ссылку на событие Polymarket или slug...",
      watch_add_btn: "Добавить",
      watch_empty: "Список избранного пуст. Вставьте ссылку Polymarket выше.",
      watch_slots: "{used} / {limit} слотов",
      wallet_watch_eyebrow: "Радар кошельков",
      wallet_watch_title: "Отслеживаемые кошельки",
      wallet_watch_empty: "Пока нет отслеживаемых кошельков. Откройте сигнал и нажмите Следить.",
      remove: "Удалить",
      filters_eyebrow: "Пороги уведомлений",
      filters_title: "Фильтры ленты и бота",
      lang_title: "Язык интерфейса",
      lang_desc: "Переключение языка терминала и уведомлений между английским, украинским и русским.",
      min_bet_title: "Минимальный размер сделки",
      min_bet_desc: "Скрывать сделки китов и смарт-кошельков меньше этой суммы в USD.",
      sports_filter_title: "Показывать Спорт и Киберспорт",
      sports_filter_desc: "Показывать NBA, CS2, UFC и футбол вместе с политикой, макро и крипто.",
      alerts_filter_title: "Мгновенные алерты в DM",
      alerts_filter_desc: "Отправлять алерты в реальном времени (<2с) в чат бота на тарифах Pro / Server.",
      alerts_pro_required: "Мгновенные алерты в DM доступны на тарифах Pro или Server.",
      on: "Вкл",
      off: "Выкл",
      pro_eyebrow: "Оплата без KYC",
      pro_title: "Мгновенные алерты <2с",
      current_plan: "Тариф: {plan}",
      per_7d: "/ 7д",
      per_30d: "/ 30д",
      tier_weekly_name: "Стартовый",
      tier_weekly_desc: "Мгновенные алерты в DM, 20 слотов избранного и безлимитные PNG-карточки на 7 дней.",
      tier_weekly_btn: "Выбрать на 7 дней",
      tier_monthly_name: "Pro Месяц",
      tier_monthly_desc: "Полный поток инсайдеров и скачков коэффициентов в реальном времени, 20 слотов и фильтры.",
      tier_monthly_btn: "Выбрать Pro Месяц",
      tier_server_name: "Discord Сервер",
      tier_server_desc: "Транслируйте живые сигналы PolySignal прямо в ваш крипто- или беттинг-сервер Discord.",
      tier_server_btn: "Выбрать лицензию",
      invoice_title: "Счёт #{id} ({plan})",
      rail_ton_title: "Telegram Wallet / TON Space (USDT или TON)",
      required_comment: "Обязательный комментарий",
      copy_btn: "Копия",
      copied_btn: "Скопировано",
      open_ton_wallet: "Открыть TON Wallet",
      verify_ton_btn: "Проверить оплату TON",
      rail_poly_title: "Polygon (USDC / USDC.e)",
      poly_tx_placeholder: "0x хэш транзакции Polygon...",
      verify_poly_btn: "Проверить TX",
      rail_unconfigured: "Адрес кошелька ещё не настроен в .env.",
      badge_FRESH_INSIDER: "Инсайдер",
      badge_SMART_WALLET: "Смарт-кошелёк",
      badge_CONVICTION_WHALE: "Кит",
      badge_ODDS_SPIKE: "Скачок",
      score_short: "Балл {score}",
      score_full: "#{id} · Балл {score}/99",
      close: "Закрыть",
      action_lbl: "Действие",
      odds_lbl: "Коэффициент",
      size_lbl: "Размер сделки",
      wallet_lbl: "Кошелёк",
      now_price: "сейчас {p}",
      wallet_pro_locked: "Инсайдер Pro",
      unlock_wallet_cta: "Открыть с Pro",
      orderbook_spike: "Скачок стакана",
      orderbook_velocity: "Скорость стакана",
      open_polymarket: "Открыть на Polymarket",
      trade_now: "Открыть рынок на Polymarket",
      add_watch_btn: "+ В избранное",
      watching_btn: "В избранном",
      follow_wallet_btn: "Следить за кошельком",
      following_wallet_btn: "Отслеживается",
      share_btn: "Поделиться",
      png_card_btn: "PNG-карточка",
      card_generating: "Генерация PNG-карточки...",
      card_error: "Не удалось создать PNG-карточку.",
      checking_tx: "Проверка подтверждения в блокчейне...",
      waiting_ton_auto: "Ожидаем перевод TON... Проверяем автоматически.",
      verified_ok: "Подтверждено ({asset})! Тариф {plan} активирован.",
      upgrade_cta: "Оформить Pro",
      ago_s: "{n}с назад",
      ago_m: "{n}м назад",
      ago_h: "{n}ч назад",
      ago_d: "{n}д назад",
      load_failed: "Не удалось загрузить данные (холодный старт или ошибка сети).",
      retry_btn: "Повторить",
    },
  };

  function safeStorageGet(key) {
    try {
      return window.localStorage ? window.localStorage.getItem(key) : null;
    } catch (_) {
      return null;
    }
  }

  function safeStorageSet(key, val) {
    try {
      if (window.localStorage) window.localStorage.setItem(key, val);
    } catch (_) {}
  }

  function detectInitialLang() {
    const saved = safeStorageGet("polysignal_lang");
    if (saved && I18N[saved]) return saved;
    const tgCode = String(tg?.initDataUnsafe?.user?.language_code || "").toLowerCase();
    if (tgCode.startsWith("uk")) return "uk";
    if (tgCode.startsWith("ru")) return "ru";
    return "en";
  }

  const state = {
    tab: "feed",
    kind: "ALL",
    buyOnly: false,
    quickMinUsd: 0,
    includeSports: false,
    search: "",
    minUsd: 3000,
    alertsEnabled: true,
    lang: detectInitialLang(),
    plan: "free",
    isPro: false,
    botUsername: "PolySignL_bot",
    signals: [],
    selectedId: null,
    newIds: new Set(),
    overview: null,
    invoice: null,
  };

  let tonPollTimer = null;
  let toastTimer = null;
  let sseSource = null;
  let initialTapeLoaded = false;
  const kpiLastValues = { total: null, top_bet: null, insiders: null };

  function t(key, vars = {}) {
    const dict = I18N[state.lang] || I18N.en;
    let str = dict[key] ?? I18N.en[key] ?? key;
    for (const [k, v] of Object.entries(vars)) {
      str = str.replaceAll(`{${k}}`, String(v));
    }
    return str;
  }

  function haptic(kind = "selection") {
    try {
      if (!tg?.HapticFeedback) return;
      if (kind === "selection") {
        tg.HapticFeedback.selectionChanged?.();
      } else {
        tg.HapticFeedback.notificationOccurred?.(kind);
      }
    } catch (_) {}
  }

  function showToast(message, opts = {}) {
    const el = document.getElementById("toast");
    if (!el) return;
    clearTimeout(toastTimer);
    const actionHtml = opts.actionLabel
      ? `<button class="btn-mini" id="toast-action-btn" type="button">${esc(opts.actionLabel)}</button>`
      : "";
    el.innerHTML = `<span>${esc(message)}</span>${actionHtml}`;
    el.hidden = false;
    if (opts.actionLabel && typeof opts.onAction === "function") {
      document.getElementById("toast-action-btn")?.addEventListener("click", () => {
        el.hidden = true;
        opts.onAction();
      });
    }
    toastTimer = setTimeout(() => {
      el.hidden = true;
    }, opts.durationMs || 4200);
  }

  function stopTonAutoPoll() {
    if (tonPollTimer) {
      clearInterval(tonPollTimer);
      tonPollTimer = null;
    }
  }

  function closeLangMenu() {
    const btn = document.getElementById("lang-menu-btn");
    const pop = document.getElementById("lang-popover");
    if (btn) btn.setAttribute("aria-expanded", "false");
    if (pop) pop.classList.remove("is-open");
  }

  function applyTranslations() {
    document.documentElement.lang = state.lang;
    const cycleLabel = document.getElementById("lang-cycle-label");
    if (cycleLabel) cycleLabel.textContent = t("lang_code");

    document.querySelectorAll(".lang-option").forEach((opt) => {
      opt.classList.toggle("is-active", opt.dataset.lang === state.lang);
    });
    document.querySelectorAll("#lang-seg-group .seg-btn").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.lang === state.lang);
    });

    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (key) el.textContent = t(key);
    });

    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      const key = el.getAttribute("data-i18n-placeholder");
      if (key) el.setAttribute("placeholder", t(key));
    });

    if (state.overview) {
      updateOverviewLabels(state.overview);
    }
    syncFilterControls();
    renderSignals({ forceRebuild: true });
    const detailPanel = document.getElementById("detail-panel");
    const detailVisible =
      state.tab === "feed" &&
      (window.innerWidth >= 1024 || detailPanel.classList.contains("is-open"));
    if (
      state.selectedId !== null &&
      detailVisible &&
      !document.getElementById("detail-content").hidden
    ) {
      openDetail(state.selectedId, { silent: true });
    }
    if (state.tab === "watchlist") {
      loadWatchlist().catch(() => {});
    }
    if (state.invoice) {
      document.getElementById("inv-title").textContent = t("invoice_title", {
        id: state.invoice.invoice_id,
        plan: String(state.invoice.plan || "").toUpperCase(),
      });
    }
  }

  async function setLanguage(lang, { persist = true } = {}) {
    if (!I18N[lang]) return;
    state.lang = lang;
    safeStorageSet("polysignal_lang", lang);
    haptic("selection");
    closeLangMenu();
    applyTranslations();
    if (persist) {
      api("/api/filters", {
        method: "POST",
        body: JSON.stringify({ lang }),
      }).catch(() => {});
    }
  }

  async function api(path, options = {}) {
    const headers = {
      "Content-Type": "application/json",
      ...(initData ? { "X-Telegram-Init-Data": initData } : {}),
      ...(options.headers || {}),
    };
    const resp = await fetch(path, { ...options, headers });
    const data = await resp.json().catch(() => ({}));
    if (!resp.ok) {
      const err = new Error(data.error || `Request failed (${resp.status})`);
      err.status = resp.status;
      throw err;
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
    if (diff < 60) return t("ago_s", { n: diff });
    if (diff < 3600) return t("ago_m", { n: Math.floor(diff / 60) });
    if (diff < 86400) return t("ago_h", { n: Math.floor(diff / 3600) });
    return t("ago_d", { n: Math.floor(diff / 86400) });
  }

  function kindMeta(kind) {
    switch (kind) {
      case "FRESH_INSIDER":
        return { label: t("badge_FRESH_INSIDER"), cls: "type-FRESH_INSIDER" };
      case "SMART_WALLET":
        return { label: t("badge_SMART_WALLET"), cls: "type-SMART_WALLET" };
      case "CONVICTION_WHALE":
        return { label: t("badge_CONVICTION_WHALE"), cls: "type-CONVICTION_WHALE" };
      case "ODDS_SPIKE":
        return { label: t("badge_ODDS_SPIKE"), cls: "type-ODDS_SPIKE" };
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

  function matchesCurrentFilters(s) {
    if (state.kind !== "ALL" && s.kind !== state.kind) return false;
    if (!state.includeSports && s.is_sports) return false;
    if (state.buyOnly && String(s.side || "").toUpperCase() !== "BUY") return false;
    if (state.quickMinUsd > 0 && s.kind !== "ODDS_SPIKE" && Number(s.notional_usdc || 0) < state.quickMinUsd) {
      return false;
    }
    if (state.search.trim()) {
      const q = state.search.trim().toLowerCase();
      const hay = `${s.market_title || ""} ${s.market_slug || ""} ${s.wallet_label || ""}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  }

  function buildSignalRowHtml(s) {
    const meta = kindMeta(s.kind);
    const isBuy = String(s.side || "").toUpperCase() === "BUY";
    const oddsStr =
      s.previous_price !== null && s.previous_price !== undefined
        ? `${(s.previous_price * 100).toFixed(1)}¢ → ${(s.price * 100).toFixed(1)}¢`
        : `${(s.price * 100).toFixed(1)}¢`;

    let liveChip = "";
    if (s.current_price !== null && s.current_price !== undefined) {
      const diffNow = s.current_price - s.price;
      if (Math.abs(diffNow) >= 0.005) {
        const cls = diffNow >= 0 ? "delta-buy" : "delta-sell";
        liveChip = `<span class="live-delta-chip mono ${cls}">→ ${(s.current_price * 100).toFixed(1)}¢</span>`;
      }
    }

    let rightMetric = "";
    if (s.notional_usdc > 0) {
      rightMetric = `<span class="size-text mono">${fmtUsd(s.notional_usdc)}</span>`;
    } else if (s.previous_price !== null && s.previous_price !== undefined) {
      const diffC = (s.price - s.previous_price) * 100;
      rightMetric = `<span class="size-text mono ${diffC >= 0 ? "delta-buy" : "delta-sell"}">${diffC >= 0 ? "+" : ""}${diffC.toFixed(1)}¢</span>`;
    }

    const walletChip = s.wallet_locked
      ? `<button class="wallet-lock-pill mono" type="button" data-unlock-pro="1">
           <svg class="icon-12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
           <span>${esc(t("wallet_pro_locked"))}</span>
         </button>`
      : s.wallet
        ? `<span class="meta-text mono">· ${esc(s.wallet_label)}</span>`
        : "";

    const extraWalletChip =
      !s.wallet_locked && s.wallet_win_rate !== null && s.wallet_win_rate !== undefined
        ? `<span class="meta-text mono">· WR ${Math.round(Number(s.wallet_win_rate) * 100)}%</span>`
        : !s.wallet_locked && s.wallet_age_hours !== null && s.wallet_age_hours !== undefined && s.wallet_age_hours <= 48
          ? `<span class="meta-text mono">· ${Number(s.wallet_age_hours).toFixed(1)}h</span>`
          : "";

    const pct = Math.max(2, Math.min(98, s.price * 100));
    return `
      <div class="row-top">
        <div class="row-badges">
          <span class="type-badge ${meta.cls}">${esc(meta.label)}</span>
          <span class="meta-text mono">${esc(t("score_short", { score: s.severity }))}</span>
          ${walletChip}
          ${extraWalletChip}
        </div>
        <span class="meta-text mono row-time">${esc(timeAgo(s.detected_at))}</span>
      </div>
      <h3 class="row-title">${esc(s.market_title)}</h3>
      <div class="row-exec">
        <div class="exec-left">
          <span class="side-pill ${isBuy ? "is-buy" : "is-sell"}">${esc(s.side)} ${esc(s.outcome)}</span>
          <span class="odds-text mono">${oddsStr}</span>
          ${liveChip}
        </div>
        <div class="exec-right">
          ${rightMetric}
          <a class="row-trade-link" href="${esc(s.polymarket_url)}" target="_blank" rel="noopener" title="${esc(t("trade_now"))}" aria-label="${esc(t("trade_now"))}">
            <svg class="icon-14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M7 17L17 7"></path>
              <path d="M7 7h10v10"></path>
            </svg>
          </a>
        </div>
      </div>
      <div class="prob-bar-track" aria-label="Probability ${pct.toFixed(0)} percent">
        <div class="prob-bar-fill ${isBuy ? "is-buy" : "is-sell"}" data-target-width="${pct.toFixed(1)}%" style="width:0%"></div>
      </div>
    `;
  }

  function renderSignals({ forceRebuild = false } = {}) {
    const container = document.getElementById("signal-tape");
    if (!state.signals.length) {
      container.innerHTML = `<div class="empty-state">${esc(t("empty_signals"))}</div>`;
      return;
    }

    const existingMap = new Map();
    if (!forceRebuild) {
      container.querySelectorAll(".signal-row[data-id]").forEach((node) => {
        existingMap.set(Number(node.dataset.id), node);
      });
    }

    if (forceRebuild || existingMap.size === 0) {
      container.innerHTML = "";
    } else {
      container.querySelectorAll(".empty-state, .skeleton-row").forEach((n) => n.remove());
    }

    const keepIds = new Set(state.signals.map((s) => s.id));
    existingMap.forEach((node, id) => {
      if (!keepIds.has(id)) node.remove();
    });

    const newlyInsertedBars = [];
    const staggerFirstLoad = !initialTapeLoaded;
    initialTapeLoaded = true;

    state.signals.forEach((s, idx) => {
      let row = existingMap.get(s.id);
      const isSelected = state.selectedId === s.id;
      const isNew = state.newIds.has(s.id);

      if (!row) {
        row = document.createElement("article");
        row.className = `signal-row kind-strip-${s.kind}${isSelected ? " is-selected" : ""}${isNew ? " is-new" : ""}${staggerFirstLoad ? " is-stagger" : ""}`;
        row.dataset.id = String(s.id);
        row.tabIndex = 0;
        if (staggerFirstLoad) {
          row.style.animationDelay = `${Math.min(idx * 35, 280)}ms`;
        }
        row.innerHTML = buildSignalRowHtml(s);
        const bar = row.querySelector(".prob-bar-fill");
        if (bar) newlyInsertedBars.push(bar);
      } else {
        row.classList.toggle("is-selected", isSelected);
        row.classList.toggle("is-new", isNew);
        const timeEl = row.querySelector(".row-time");
        if (timeEl) timeEl.textContent = timeAgo(s.detected_at);
      }

      const refNode = container.children[idx] || null;
      if (row !== refNode) {
        container.insertBefore(row, refNode);
      }
    });

    if (newlyInsertedBars.length) {
      requestAnimationFrame(() => {
        requestAnimationFrame(() => {
          newlyInsertedBars.forEach((bar) => {
            bar.style.width = bar.dataset.targetWidth || "0%";
          });
        });
      });
    }
  }

  function openDetail(sigId, { silent = false } = {}) {
    const sig = state.signals.find((x) => x.id === sigId);
    if (!sig) return;
    if (!silent) haptic("selection");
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
      document.body.classList.add("drawer-open");
      try {
        tg?.BackButton?.show?.();
      } catch (_) {}
    }

    const meta = kindMeta(sig.kind);
    const isBuy = String(sig.side || "").toUpperCase() === "BUY";
    let oddsVal =
      sig.previous_price !== null && sig.previous_price !== undefined
        ? `${(sig.previous_price * 100).toFixed(1)}¢ → ${(sig.price * 100).toFixed(1)}¢`
        : `${(sig.price * 100).toFixed(1)}¢`;
    if (sig.current_price !== null && sig.current_price !== undefined) {
      oddsVal += ` (${t("now_price", { p: `${(sig.current_price * 100).toFixed(1)}¢` })})`;
    }

    const walletHtml = sig.wallet_locked
      ? `<button class="wallet-lock-pill mono" type="button" id="detail-unlock-pro-btn">
           <svg class="icon-12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
           <span>${esc(t("unlock_wallet_cta"))}</span>
         </button>`
      : sig.wallet
        ? `<a href="${esc(sig.wallet_profile_url)}" target="_blank" rel="noopener">${esc(sig.wallet_label)}</a>`
        : esc(sig.wallet_label || t("orderbook_velocity"));

    const reasonsHtml = (sig.reason_lines || [])
      .map((r) => `<li>${esc(r)}</li>`)
      .join("");

    const followBtnHtml =
      sig.wallet && !sig.wallet_locked
        ? `<button class="btn-secondary" id="follow-wallet-btn">${esc(t("follow_wallet_btn"))}</button>`
        : "";

    content.innerHTML = `
      <div class="drawer-sticky-head">
        <div class="drawer-grab" aria-hidden="true"></div>
        <div class="detail-header">
          <div class="row-badges">
            <span class="type-badge ${meta.cls}">${esc(meta.label)}</span>
            <span class="meta-text mono">${esc(t("score_full", { id: sig.id, score: sig.severity }))}</span>
          </div>
          <button class="close-drawer-btn" id="close-drawer-btn">${esc(t("close"))}</button>
        </div>
      </div>
      <h3 class="detail-title">${esc(sig.market_title)}</h3>
      ${renderProbBar(sig.price, isBuy)}
      <div class="detail-grid">
        <div class="detail-cell">
          <span class="cell-label">${esc(t("action_lbl"))}</span>
          <span class="detail-val mono">${esc(sig.side)} ${esc(sig.outcome)}</span>
        </div>
        <div class="detail-cell">
          <span class="cell-label">${esc(t("odds_lbl"))}</span>
          <span class="detail-val mono">${esc(oddsVal)}</span>
        </div>
        <div class="detail-cell">
          <span class="cell-label">${esc(t("size_lbl"))}</span>
          <span class="detail-val mono">${sig.notional_usdc > 0 ? fmtUsd(sig.notional_usdc) : esc(t("orderbook_spike"))}</span>
        </div>
        <div class="detail-cell">
          <span class="cell-label">${esc(t("wallet_lbl"))}</span>
          <span class="detail-val mono">${walletHtml}</span>
        </div>
      </div>
      <ul class="reason-list">${reasonsHtml}</ul>
      <div class="detail-actions">
        <a class="btn-primary" href="${esc(sig.polymarket_url)}" target="_blank" rel="noopener">${esc(t("open_polymarket"))}</a>
        <button class="btn-secondary" id="watch-from-detail-btn" data-slug="${esc(sig.event_slug || sig.market_slug)}">${esc(t("add_watch_btn"))}</button>
        ${followBtnHtml}
        <button class="btn-secondary" id="render-card-btn" data-id="${sig.id}">${esc(t("png_card_btn"))}</button>
        <button class="btn-secondary" id="share-signal-btn">${esc(t("share_btn"))}</button>
      </div>
      <div id="card-preview-slot"></div>
    `;

    document.getElementById("close-drawer-btn").addEventListener("click", closeDetail);
    document.getElementById("detail-unlock-pro-btn")?.addEventListener("click", () => switchTab("pro"));

    document.getElementById("render-card-btn").addEventListener("click", () => {
      haptic("selection");
      const slot = document.getElementById("card-preview-slot");
      slot.innerHTML = `<div class="card-loading">${esc(t("card_generating"))}</div>`;
      const img = new Image();
      img.className = "card-preview-img";
      img.alt = "PolySignal PNG Receipt Card";
      img.onload = () => {
        slot.innerHTML = "";
        slot.appendChild(img);
      };
      img.onerror = () => {
        slot.innerHTML = `<div class="card-loading">${esc(t("card_error"))}</div>`;
      };
      img.src = `/api/signals/${sig.id}/card.png?t=${Date.now()}`;
    });

    document.getElementById("share-signal-btn").addEventListener("click", () => {
      haptic("selection");
      const shareText = `${sig.market_title} — ${sig.side} ${sig.outcome} @ ${(sig.price * 100).toFixed(1)}c via @${state.botUsername}`;
      const url = `https://t.me/share/url?url=${encodeURIComponent(sig.polymarket_url)}&text=${encodeURIComponent(shareText)}`;
      if (tg?.openTelegramLink) {
        tg.openTelegramLink(url);
      } else {
        window.open(url, "_blank", "noopener");
      }
    });

    document.getElementById("follow-wallet-btn")?.addEventListener("click", async (ev) => {
      const btn = ev.currentTarget;
      btn.disabled = true;
      try {
        await api("/api/wallet-watches", {
          method: "POST",
          body: JSON.stringify({ wallet: sig.wallet, label: sig.wallet_label }),
        });
        haptic("success");
        btn.textContent = t("following_wallet_btn");
      } catch (err) {
        btn.disabled = false;
        haptic("error");
        showToast(
          err.message,
          err.status === 403 ? { actionLabel: t("upgrade_cta"), onAction: () => switchTab("pro") } : {}
        );
      }
    });

    document.getElementById("watch-from-detail-btn").addEventListener("click", async (ev) => {
      const btn = ev.currentTarget;
      btn.disabled = true;
      try {
        await api("/api/watchlist", {
          method: "POST",
          body: JSON.stringify({ query: btn.dataset.slug }),
        });
        haptic("success");
        btn.textContent = t("watching_btn");
      } catch (err) {
        btn.disabled = false;
        haptic("error");
        showToast(
          err.message,
          err.status === 403 ? { actionLabel: t("upgrade_cta"), onAction: () => switchTab("pro") } : {}
        );
      }
    });
  }

  function closeDetail() {
    document.getElementById("detail-panel").classList.remove("is-open");
    document.getElementById("drawer-backdrop").hidden = true;
    document.body.classList.remove("drawer-open");
    try {
      tg?.BackButton?.hide?.();
    } catch (_) {}
  }

  if (tg?.BackButton) {
    try {
      tg.BackButton.onClick(() => closeDetail());
    } catch (_) {}
  }

  function animateCount(el, key, targetVal, formatter) {
    if (!el) return;
    const prev = kpiLastValues[key];
    kpiLastValues[key] = targetVal;
    if (prev === targetVal) {
      el.textContent = formatter(targetVal);
      return;
    }
    const startVal = prev === null ? 0 : prev;
    const duration = 480;
    const startTime = performance.now();
    function step(now) {
      const p = Math.min(1, (now - startTime) / duration);
      const eased = 1 - Math.pow(1 - p, 3);
      const curr = startVal + (targetVal - startVal) * eased;
      el.textContent = formatter(curr);
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  function updateOverviewLabels(data) {
    animateCount(document.getElementById("kpi-total"), "total", Number(data.metrics.total ?? 0), (v) =>
      String(Math.round(v))
    );
    animateCount(document.getElementById("kpi-top-bet"), "top_bet", Number(data.metrics.top_bet ?? 0), fmtUsd);
    animateCount(document.getElementById("kpi-insiders"), "insiders", Number(data.metrics.insiders ?? 0), (v) =>
      String(Math.round(v))
    );
    document.getElementById("streams-count").textContent =
      data.streams_count > 0 ? `${t("live")} · ${data.streams_count}` : t("live");

    const isPro = Boolean(data.user.is_pro);
    state.isPro = isPro;
    state.botUsername = data.bot_username || "PolySignL_bot";
    const label = isPro ? state.plan.toUpperCase() : t("plan_free");
    const pill = document.getElementById("plan-pill");
    pill.textContent = label;
    pill.classList.toggle("is-pro", isPro);
    document.getElementById("pro-plan-status").textContent = t("current_plan", { plan: label });

    const proTag = document.getElementById("alerts-pro-tag");
    if (proTag) proTag.hidden = isPro;
  }

  async function loadOverview() {
    const data = await api("/api/overview");
    state.overview = data;
    state.plan = data.user.plan || "free";
    state.minUsd = Number(data.user.min_usd || 3000);
    state.includeSports = Boolean(data.user.include_sports);
    state.alertsEnabled = Boolean(data.user.alerts_enabled);

    const savedLocal = safeStorageGet("polysignal_lang");
    if (!savedLocal && data.user.lang && I18N[data.user.lang] && data.user.lang !== state.lang) {
      state.lang = data.user.lang;
      applyTranslations();
    } else {
      updateOverviewLabels(data);
      syncFilterControls();
    }
  }

  function syncFilterControls() {
    const sportsQuick = document.getElementById("sports-toggle");
    sportsQuick.setAttribute("aria-pressed", String(state.includeSports));

    const buyQuick = document.getElementById("buy-only-toggle");
    if (buyQuick) buyQuick.setAttribute("aria-pressed", String(state.buyOnly));

    const sizeQuick = document.getElementById("size-quick-btn");
    if (sizeQuick) {
      sizeQuick.textContent = state.quickMinUsd > 0 ? `$${state.quickMinUsd / 1000}K+` : "$0+";
      sizeQuick.classList.toggle("is-active", state.quickMinUsd > 0);
    }

    const filterSports = document.getElementById("filter-sports-btn");
    filterSports.setAttribute("aria-pressed", String(state.includeSports));
    filterSports.textContent = state.includeSports ? t("on") : t("off");

    const filterAlerts = document.getElementById("filter-alerts-btn");
    filterAlerts.setAttribute("aria-pressed", String(state.alertsEnabled));
    filterAlerts.textContent = state.alertsEnabled ? t("on") : t("off");

    document.querySelectorAll("#min-bet-group .seg-btn").forEach((btn) => {
      btn.classList.toggle("is-active", Number(btn.dataset.usd) === state.minUsd);
    });
  }

  async function loadSignals() {
    const params = new URLSearchParams({
      kind: state.kind,
      side: state.buyOnly ? "BUY" : "ALL",
      sports: state.includeSports ? "1" : "0",
      min_usd: String(state.quickMinUsd || 0),
      q: state.search,
      limit: "40",
    });
    const data = await api(`/api/signals?${params.toString()}`);
    state.signals = data.signals || [];
    renderSignals();
  }

  function connectSse() {
    if (sseSource || typeof EventSource === "undefined") return;
    try {
      sseSource = new EventSource("/api/stream");
      sseSource.onmessage = (ev) => {
        if (!ev.data) return;
        let sig = null;
        try {
          sig = JSON.parse(ev.data);
        } catch (_) {
          return;
        }
        if (!sig || !sig.id || state.signals.some((x) => x.id === sig.id)) return;
        if (!matchesCurrentFilters(sig)) return;
        state.newIds.add(sig.id);
        state.signals = [sig, ...state.signals].slice(0, 50);
        if (state.tab === "feed") {
          renderSignals();
        }
        setTimeout(() => state.newIds.delete(sig.id), 1500);
      };
      sseSource.onerror = () => {
        if (sseSource) {
          sseSource.close();
          sseSource = null;
        }
        setTimeout(connectSse, 5000);
      };
    } catch (_) {}
  }

  async function loadWatchlist() {
    const limit = state.isPro ? 20 : 1;
    const [mktData, walData] = await Promise.all([
      api("/api/watchlist"),
      api("/api/wallet-watches"),
    ]);

    const items = mktData.items || [];
    document.getElementById("watch-quota").textContent = t("watch_slots", { used: items.length, limit });
    const list = document.getElementById("watch-list");
    if (!items.length) {
      list.innerHTML = `<div class="empty-state">${esc(t("watch_empty"))}</div>`;
    } else {
      list.innerHTML = items
        .map(
          (w) => `
        <div class="watch-item">
          <div>
            <div class="setting-title">${esc(w.question)}</div>
            <div class="meta-text mono">${esc(w.slug)}</div>
          </div>
          <button class="btn-mini unwatch-btn" data-slug="${esc(w.slug)}">${esc(t("remove"))}</button>
        </div>`
        )
        .join("");
    }

    const walItems = walData.items || [];
    document.getElementById("wallet-watch-quota").textContent = t("watch_slots", {
      used: walItems.length,
      limit,
    });
    const walList = document.getElementById("wallet-watch-list");
    if (!walItems.length) {
      walList.innerHTML = `<div class="empty-state">${esc(t("wallet_watch_empty"))}</div>`;
    } else {
      walList.innerHTML = walItems
        .map(
          (w) => `
        <div class="watch-item">
          <div>
            <div class="setting-title mono">${esc(w.label)}</div>
            <div class="meta-text mono">${esc(w.wallet)}</div>
          </div>
          <button class="btn-mini unwatch-wallet-btn" data-wallet="${esc(w.wallet)}">${esc(t("remove"))}</button>
        </div>`
        )
        .join("");
    }
  }

  function switchTab(tab) {
    state.tab = tab;
    haptic("selection");
    closeLangMenu();
    if (tab !== "pro") stopTonAutoPoll();
    closeDetail();
    document.querySelectorAll(".tab-view").forEach((el) => {
      el.classList.toggle("is-active", el.id === `tab-${tab}`);
    });
    document.querySelectorAll(".nav-pill, .dock-btn").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.tab === tab);
    });
    if (tab === "watchlist") loadWatchlist().catch((err) => showToast(err.message));
  }

  document.querySelectorAll(".nav-pill, .dock-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  // Animated Language Popover
  const langMenuBtn = document.getElementById("lang-menu-btn");
  const langPopover = document.getElementById("lang-popover");
  langMenuBtn.addEventListener("click", (ev) => {
    ev.stopPropagation();
    haptic("selection");
    const nextOpen = !langPopover.classList.contains("is-open");
    langPopover.classList.toggle("is-open", nextOpen);
    langMenuBtn.setAttribute("aria-expanded", String(nextOpen));
  });

  document.querySelectorAll(".lang-option").forEach((opt) => {
    opt.addEventListener("click", () => setLanguage(opt.dataset.lang));
  });

  document.querySelectorAll("#lang-seg-group .seg-btn").forEach((btn) => {
    btn.addEventListener("click", () => setLanguage(btn.dataset.lang));
  });

  document.addEventListener("click", (ev) => {
    if (!ev.target.closest("#lang-dropdown")) {
      closeLangMenu();
    }
  });

  document.querySelectorAll(".kind-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      haptic("selection");
      state.kind = btn.dataset.kind;
      document.querySelectorAll(".kind-pill").forEach((b) => b.classList.remove("is-active"));
      btn.classList.add("is-active");
      loadSignals().catch((err) => showToast(err.message));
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
    haptic("selection");
    const res = await api("/api/filters", { method: "POST", body: JSON.stringify(patch) });
    state.minUsd = Number(res.min_usd);
    state.includeSports = Boolean(res.include_sports);
    state.alertsEnabled = Boolean(res.alerts_enabled);
    syncFilterControls();
    await loadSignals();
  }

  document.getElementById("buy-only-toggle").addEventListener("click", () => {
    haptic("selection");
    state.buyOnly = !state.buyOnly;
    syncFilterControls();
    loadSignals().catch((err) => showToast(err.message));
  });

  document.getElementById("size-quick-btn").addEventListener("click", () => {
    haptic("selection");
    const idx = QUICK_USD_STEPS.indexOf(state.quickMinUsd);
    state.quickMinUsd = QUICK_USD_STEPS[(idx + 1) % QUICK_USD_STEPS.length];
    syncFilterControls();
    loadSignals().catch((err) => showToast(err.message));
  });

  document.getElementById("sports-toggle").addEventListener("click", () => {
    saveFilterPatch({ include_sports: !state.includeSports }).catch(() => {
      state.includeSports = !state.includeSports;
      syncFilterControls();
      loadSignals().catch(() => {});
    });
  });
  document.getElementById("filter-sports-btn").addEventListener("click", () => {
    saveFilterPatch({ include_sports: !state.includeSports }).catch((err) => showToast(err.message));
  });
  document.getElementById("filter-alerts-btn").addEventListener("click", () => {
    if (!state.isPro) {
      haptic("error");
      showToast(t("alerts_pro_required"), {
        actionLabel: t("upgrade_cta"),
        onAction: () => switchTab("pro"),
      });
      return;
    }
    saveFilterPatch({ alerts_enabled: !state.alertsEnabled }).catch((err) => showToast(err.message));
  });
  document.querySelectorAll("#min-bet-group .seg-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      saveFilterPatch({ min_usd: Number(btn.dataset.usd) }).catch((err) => showToast(err.message));
    });
  });

  document.getElementById("signal-tape").addEventListener("click", (ev) => {
    if (ev.target.closest("[data-unlock-pro]")) {
      ev.stopPropagation();
      switchTab("pro");
      return;
    }
    if (ev.target.closest(".row-trade-link")) {
      ev.stopPropagation();
      return;
    }
    const row = ev.target.closest(".signal-row");
    if (row) openDetail(Number(row.dataset.id));
  });

  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") {
      closeLangMenu();
      closeDetail();
      return;
    }
    const tag = (document.activeElement?.tagName || "").toUpperCase();
    if (tag === "INPUT" || tag === "TEXTAREA" || state.tab !== "feed" || !state.signals.length) return;
    if (ev.key === "j" || ev.key === "J") {
      ev.preventDefault();
      const idx = state.signals.findIndex((s) => s.id === state.selectedId);
      const next = state.signals[Math.min(state.signals.length - 1, idx + 1)];
      if (next) openDetail(next.id, { silent: true });
    } else if (ev.key === "k" || ev.key === "K") {
      ev.preventDefault();
      const idx = state.signals.findIndex((s) => s.id === state.selectedId);
      const prev = state.signals[Math.max(0, idx <= 0 ? 0 : idx - 1)];
      if (prev) openDetail(prev.id, { silent: true });
    } else if (ev.key === "Enter" && state.selectedId !== null) {
      const sig = state.signals.find((s) => s.id === state.selectedId);
      if (sig?.polymarket_url) {
        window.open(sig.polymarket_url, "_blank", "noopener");
      }
    }
  });

  document.getElementById("drawer-backdrop").addEventListener("click", closeDetail);
  window.addEventListener("resize", () => {
    if (window.innerWidth >= 1024) {
      document.getElementById("drawer-backdrop").hidden = true;
      document.body.classList.remove("drawer-open");
    }
  });

  document.getElementById("watch-form").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const input = document.getElementById("watch-input");
    const status = document.getElementById("watch-status");
    status.hidden = true;
    try {
      await api("/api/watchlist", { method: "POST", body: JSON.stringify({ query: input.value }) });
      haptic("success");
      input.value = "";
      await loadWatchlist();
    } catch (err) {
      haptic("error");
      status.textContent = err.message;
      status.hidden = false;
      if (err.status === 403) {
        showToast(err.message, { actionLabel: t("upgrade_cta"), onAction: () => switchTab("pro") });
      }
    }
  });

  document.getElementById("watch-list").addEventListener("click", async (ev) => {
    const btn = ev.target.closest(".unwatch-btn");
    if (!btn) return;
    haptic("selection");
    await api(`/api/watchlist/${encodeURIComponent(btn.dataset.slug)}`, { method: "DELETE" });
    await loadWatchlist();
  });

  document.getElementById("wallet-watch-list").addEventListener("click", async (ev) => {
    const btn = ev.target.closest(".unwatch-wallet-btn");
    if (!btn) return;
    haptic("selection");
    await api(`/api/wallet-watches/${encodeURIComponent(btn.dataset.wallet)}`, { method: "DELETE" });
    await loadWatchlist();
  });

  document.querySelectorAll(".buy-tier-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      stopTonAutoPoll();
      haptic("selection");
      try {
        const inv = await api("/api/invoices", {
          method: "POST",
          body: JSON.stringify({ tier: btn.dataset.tier }),
        });
        state.invoice = inv;
        document.getElementById("invoice-box").hidden = false;
        document.getElementById("inv-title").textContent = t("invoice_title", {
          id: inv.invoice_id,
          plan: inv.plan.toUpperCase(),
        });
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
      } catch (err) {
        haptic("error");
        showToast(err.message);
      }
    });
  });

  document.querySelectorAll(".copy-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const target = document.getElementById(btn.dataset.copy);
      if (target) {
        await navigator.clipboard.writeText(target.textContent || "");
        haptic("success");
        btn.textContent = t("copied_btn");
        setTimeout(() => (btn.textContent = t("copy_btn")), 1200);
      }
    });
  });

  async function verifyCurrentInvoice(method, txHash = "", { silent = false } = {}) {
    if (!state.invoice) return false;
    const status = document.getElementById("inv-status");
    if (!silent) {
      status.hidden = false;
      status.textContent = t("checking_tx");
    }
    try {
      const res = await api(`/api/invoices/${state.invoice.invoice_id}/verify`, {
        method: "POST",
        body: JSON.stringify({ method, tx_hash: txHash }),
      });
      stopTonAutoPoll();
      haptic("success");
      status.hidden = false;
      status.textContent = t("verified_ok", {
        asset: res.asset,
        plan: String(res.plan || "").toUpperCase(),
      });
      await loadOverview();
      await loadSignals();
      return true;
    } catch (err) {
      if (!silent) {
        haptic("error");
        status.hidden = false;
        status.textContent = err.message;
      }
      return false;
    }
  }

  document.getElementById("open-ton-wallet-btn").addEventListener("click", () => {
    if (!state.invoice) return;
    stopTonAutoPoll();
    const status = document.getElementById("inv-status");
    status.hidden = false;
    status.textContent = t("waiting_ton_auto");
    let attempts = 0;
    tonPollTimer = setInterval(async () => {
      attempts += 1;
      if (attempts > 30 || state.tab !== "pro" || !state.invoice) {
        stopTonAutoPoll();
        return;
      }
      await verifyCurrentInvoice("ton", "", { silent: true });
    }, 6000);
  });

  document.getElementById("verify-ton-btn").addEventListener("click", () => {
    verifyCurrentInvoice("ton");
  });
  document.getElementById("verify-poly-btn").addEventListener("click", () => {
    verifyCurrentInvoice("polygon", document.getElementById("poly-tx-input").value);
  });

  async function bootApp() {
    const tape = document.getElementById("signal-tape");
    if (tape && !tape.querySelector(".signal-row")) {
      tape.innerHTML =
        '<div class="skeleton-row" aria-hidden="true"><div class="skel-bar w-30"></div><div class="skel-bar w-85"></div><div class="skel-bar w-55"></div></div>'.repeat(
          3
        );
    }
    try {
      await Promise.all([loadOverview(), loadSignals()]);
      connectSse();
    } catch (_) {
      if (tape) {
        tape.innerHTML = `
          <div class="empty-state">
            <p class="muted-copy">${esc(t("load_failed"))}</p>
            <div class="empty-retry-wrap">
              <button class="btn-secondary" id="boot-retry-btn" type="button">${esc(t("retry_btn"))}</button>
            </div>
          </div>
        `;
        document.getElementById("boot-retry-btn")?.addEventListener("click", () => {
          haptic("selection");
          bootApp();
        });
      }
    }
  }

  (async () => {
    applyTranslations();
    await bootApp();
    setInterval(() => {
      if (state.tab === "feed") {
        loadOverview().catch(() => {});
      }
    }, 30000);
  })();
})();
