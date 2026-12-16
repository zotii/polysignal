(() => {
  function safeGet(k) {
    try { return window.localStorage ? window.localStorage.getItem(k) : null; } catch (_) { return null; }
  }
  function safeSet(k, v) {
    try { if (window.localStorage) window.localStorage.setItem(k, v); } catch (_) {}
  }

  const I18N = {
    en: {
      nav_pipeline: "Pipeline",
      nav_triggers: "Triggers",
      nav_pricing: "Pricing",
      nav_open_app: "Open Terminal",
      hero_eyebrow: "POLYMARKET FLOW INSTRUMENT · <2S LATENCY",
      hero_title: "Catch fresh insider wallets before the headline breaks.",
      hero_sub: "PolySignal streams Polymarket CLOB orderbooks and Data API v2 trades 24/7, isolates new wallets and 5c+ velocity spikes, and delivers instant alerts to Telegram and Discord.",
      cta_terminal: "Open Live Terminal",
      cta_bot: "Start @PolySignL_bot",
      spec_1: "120+ live CLOB streams",
      spec_2: "Zero-KYC TON & Polygon",
      spec_3: "1200×675 PNG Receipts",
      spec_badge: "FRESH INSIDER",
      spec_market: "Example: High-conviction fresh wallet entry before resolution",
      spec_lbl_action: "Action",
      spec_lbl_size: "Size",
      spec_lbl_age: "Wallet Age",
      spec_sample_note: "Illustrative signal layout",
      pipe_eyebrow: "REAL-TIME ARCHITECTURE",
      pipe_title: "From raw Polymarket fill to your Telegram in under 2 seconds.",
      step1_title: "1. Live CLOB & Trade Capture",
      step1_desc: "WebSocket monitors 60 top markets (120 outcome tokens) with 10s heartbeats while Data API v2 polls $2,500+ fills.",
      step2_title: "2. Anti-Noise & Wallet Profiling",
      step2_desc: "Filters out 99c sweeps, 1c dust, and sports noise unless toggled. Profiles wallet age, market count, win rate, and PnL.",
      step3_title: "3. Instant Alert & PNG Receipt",
      step3_desc: "Pushes via SSE to the terminal, DMs Pro subscribers <2s, and renders 1200×675 Warm Graphite PNG cards for X.",
      trig_eyebrow: "DETECTION ENGINE",
      trig_title: "Four deterministic triggers. Zero guesswork.",
      trig1_tag: "FRESH INSIDER",
      trig1_title: "New Concentrated Wallets",
      trig1_desc: "Flags wallets <72 hours old with <=3 markets dropping $3,000+ on a single outcome.",
      trig2_tag: "SMART MONEY",
      trig2_title: "Proven Profitable Traders",
      trig2_desc: "Tracks wallets with >=60% win rate, 5+ closed positions, and $5,000+ realized PnL.",
      trig3_tag: "CONVICTION WHALE",
      trig3_title: "High-Notional Prints",
      trig3_desc: "Captures single $15,000+ fills inside active probability bands (4c–92c).",
      trig4_tag: "ODDS SPIKE",
      trig4_title: "60s Velocity Repricing",
      trig4_desc: "Detects 5c+ orderbook moves within 60 seconds before broader news feeds catch up.",
      price_eyebrow: "ZERO-KYC CRYPTO BILLING",
      price_title: "Pay in 10 seconds with TON or Polygon USDC.",
      p1_name: "STARTER PASS",
      p1_desc: "Instant <2s DM alerts, 20 market & wallet watchlists, unlocked Insider wallets.",
      p2_name: "PRO MONTHLY",
      p2_desc: "Full real-time insider + odds-spike feed, custom USD filters, 20 watchlists, PNG cards.",
      p3_name: "DISCORD SERVER",
      p3_desc: "Stream branded live PolySignal embeds straight into your community Discord via /setwebhook.",
      per_7d: "/ 7d",
      per_30d: "/ 30d",
      p_cta: "Open in Terminal",
      p_cta_pro: "Get Pro via TON",
      p_cta_bot: "Configure in Bot",
    },
    uk: {
      nav_pipeline: "Як працює",
      nav_triggers: "Тригери",
      nav_pricing: "Тарифи",
      nav_open_app: "Відкрити термінал",
      hero_eyebrow: "РАДАР ПОТОКУ POLYMARKET · ЗАТРИМКА <2С",
      hero_title: "Лови свіжих інсайдерів до того, як вийдуть новини.",
      hero_sub: "PolySignal 24/7 слухає стакани CLOB і великі угоди Data API v2, відсіює сміття та миттєво шле алерти про нові гаманці й стрибки 5¢+ у Telegram та Discord.",
      cta_terminal: "Відкрити живий термінал",
      cta_bot: "Запустити @PolySignL_bot",
      spec_1: "120+ живих потоків CLOB",
      spec_2: "TON та Polygon без KYC",
      spec_3: "PNG-картки 1200×675",
      spec_badge: "ІНСАЙДЕР",
      spec_market: "Приклад: вхід нового гаманця на велику суму до виходу новини",
      spec_lbl_action: "Дія",
      spec_lbl_size: "Сума",
      spec_lbl_age: "Вік гаманця",
      spec_sample_note: "Приклад картки сигналу",
      pipe_eyebrow: "АРХІТЕКТУРА РЕАЛЬНОГО ЧАСУ",
      pipe_title: "Від угоди на Polymarket до твого Telegram менше ніж за 2 секунди.",
      step1_title: "1. Захоплення стакану CLOB і угод",
      step1_desc: "WebSocket тримає 60 топ-ринків (120 токенів) з пінгом кожні 10с, а Data API v2 підтягує угоди від $2,500.",
      step2_title: "2. Анти-шум і профілювання гаманця",
      step2_desc: "Відкидає 99¢/1¢ сміття й спорт за замовчуванням. Перевіряє вік гаманця, кількість ринків, вінрейт і PnL.",
      step3_title: "3. Миттєвий алерт і PNG-чек",
      step3_desc: "Пушить по SSE в термінал, надсилає DM Pro-підписникам за <2с і рендерить PNG-картку 1200×675 для X.",
      trig_eyebrow: "РУШІЙ ДЕТЕКЦІЇ",
      trig_title: "Чотири чіткі тригери. Без води.",
      trig1_tag: "ІНСАЙДЕР",
      trig1_title: "Нові концентровані гаманці",
      trig1_desc: "Знаходить гаманці молодші 72 год із <=3 ринками та входом від $3,000+ в одну подію.",
      trig2_tag: "СМАРТ-ГАМАНЕЦЬ",
      trig2_title: "Плюсові профі-трейдери",
      trig2_desc: "Відстежує гаманці з вінрейтом >=60%, 5+ позиціями та $5,000+ підтвердженого прибутку.",
      trig3_tag: "КИТ",
      trig3_title: "Великі угоди $15K+",
      trig3_desc: "Фіксує поодинокі угоди від $15,000+ всередині активного діапазону (4¢–92¢).",
      trig4_tag: "СТРИБОК",
      trig4_title: "Різкий рух за 60с",
      trig4_desc: "Ловить зміну ціни в стакані на 5¢+ за хвилину ще до реакції новинних стрічок.",
      price_eyebrow: "ОПЛАТА БЕЗ KYC",
      price_title: "Підключення за 10 секунд через TON або Polygon USDC.",
      p1_name: "СТАРТОВИЙ",
      p1_desc: "Миттєві алерти <2с у DM, 20 слотів ринків/гаманців, відкриті адреси інсайдерів.",
      p2_name: "PRO МІСЯЦЬ",
      p2_desc: "Повний живий потік інсайдерів і стрибків, кастомні фільтри, 20 слотів, PNG-картки.",
      p3_name: "DISCORD СЕРВЕР",
      p3_desc: "Трансляція живих сигналів прямо у ваш Discord-сервер через /setwebhook.",
      per_7d: "/ 7д",
      per_30d: "/ 30д",
      p_cta: "Відкрити термінал",
      p_cta_pro: "Оформити Pro в TON",
      p_cta_bot: "Налаштувати в боті",
    },
    ru: {
      nav_pipeline: "Как работает",
      nav_triggers: "Триггеры",
      nav_pricing: "Тарифы",
      nav_open_app: "Открыть терминал",
      hero_eyebrow: "РАДАР ПОТОКА POLYMARKET · ЗАДЕРЖКА <2С",
      hero_title: "Лови свежих инсайдеров до выхода новостей.",
      hero_sub: "PolySignal 24/7 слушает стаканы CLOB и крупные сделки Data API v2, отсекает шум и мгновенно шлёт алерты о новых кошельках и скачках 5¢+ в Telegram и Discord.",
      cta_terminal: "Открыть живой терминал",
      cta_bot: "Запустить @PolySignL_bot",
      spec_1: "120+ живых потоков CLOB",
      spec_2: "TON и Polygon без KYC",
      spec_3: "PNG-карточки 1200×675",
      spec_badge: "ИНСАЙДЕР",
      spec_market: "Пример: крупный вход нового кошелька до выхода новости",
      spec_lbl_action: "Действие",
      spec_lbl_size: "Сумма",
      spec_lbl_age: "Возраст",
      spec_sample_note: "Пример карточки сигнала",
      pipe_eyebrow: "АРХИТЕКТУРА РЕАЛЬНОГО ВРЕМЕНИ",
      pipe_title: "От сделки на Polymarket до вашего Telegram меньше чем за 2 секунды.",
      step1_title: "1. Захват стакана CLOB и сделок",
      step1_desc: "WebSocket держит 60 топ-рынков (120 токенов) с пингом каждые 10с, а Data API v2 собирает сделки от $2,500.",
      step2_title: "2. Анти-шум и профилирование кошелька",
      step2_desc: "Убирает 99¢/1¢ пыль и спорт по умолчанию. Проверяет возраст кошелька, число рынков, винрейт и PnL.",
      step3_title: "3. Мгновенный алерт и PNG-чек",
      step3_desc: "Пушит по SSE в терминал, шлёт DM Pro-подписчикам за <2с и рендерит PNG-карточку 1200×675 для X.",
      trig_eyebrow: "ДВИЖОК ДЕТЕКЦИИ",
      trig_title: "Четыре чётких триггера. Без гадания.",
      trig1_tag: "ИНСАЙДЕР",
      trig1_title: "Новые концентрированные кошельки",
      trig1_desc: "Находит кошельки моложе 72ч с <=3 рынками и входом от $3,000+ на один исход.",
      trig2_tag: "СМАРТ-КОШЕЛЁК",
      trig2_title: "Прибыльные профи-трейдеры",
      trig2_desc: "Отслеживает кошельки с винрейтом >=60%, 5+ позициями и $5,000+ подтверждённого PnL.",
      trig3_tag: "КИТ",
      trig3_title: "Крупные сделки $15K+",
      trig3_desc: "Фиксирует одиночные сделки от $15,000+ внутри активного диапазона (4¢–92¢).",
      trig4_tag: "СКАЧОК",
      trig4_title: "Резкий сдвиг за 60с",
      trig4_desc: "Ловит движение цены в стакане на 5¢+ за минуту раньше новостных лент.",
      price_eyebrow: "ОПЛАТА БЕЗ KYC",
      price_title: "Подключение за 10 секунд через TON или Polygon USDC.",
      p1_name: "СТАРТОВЫЙ",
      p1_desc: "Мгновенные алерты <2с в DM, 20 слотов рынков/кошельков, открытые адреса инсайдеров.",
      p2_name: "PRO МЕСЯЦ",
      p2_desc: "Полный живой поток инсайдеров и скачков, кастомные фильтры, 20 слотов, PNG-карточки.",
      p3_name: "DISCORD СЕРВЕР",
      p3_desc: "Трансляция живых сигналов прямо в ваш Discord-сервер через /setwebhook.",
      per_7d: "/ 7д",
      per_30d: "/ 30д",
      p_cta: "Открыть терминал",
      p_cta_pro: "Оформить Pro в TON",
      p_cta_bot: "Настроить в боте",
    },
  };

  const STAGE_DATA = [
    {
      tag: "STAGE 01 · INGEST",
      rows: [
        ["SOURCE", "wss://ws-subscriptions-clob.polymarket.com"],
        ["FILTER", "0.04 <= price <= 0.92 · $2,500+ notional"],
        ["STREAM", "120 active token books · 10s heartbeat"],
      ],
    },
    {
      tag: "STAGE 02 · SCORE",
      rows: [
        ["WALLET AGE", "4.2h (Fresh Insider threshold <= 72h)"],
        ["CONVICTION", "$18,400 BUY Yes @ 24.0c (1 market)"],
        ["SCORE", "92 / 99 · Passed sports & dust guard"],
      ],
    },
    {
      tag: "STAGE 03 · DISPATCH",
      rows: [
        ["TERMINAL", "SSE push < 1s + orange arrival highlight"],
        ["TELEGRAM", "Instant Pro DM + Watchlist alert"],
        ["SHARE CARD", "1200x675 Warm Graphite PNG ready for X"],
      ],
    },
  ];

  let currentLang = safeGet("polysignal_lang") || "en";
  if (!I18N[currentLang]) currentLang = "en";

  function applyLang(lang) {
    currentLang = I18N[lang] ? lang : "en";
    safeSet("polysignal_lang", currentLang);
    document.documentElement.lang = currentLang;
    document.querySelectorAll("#l-lang-group .l-lang-btn").forEach((b) => {
      b.classList.toggle("is-active", b.dataset.lang === currentLang);
    });
    const dict = I18N[currentLang];
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const k = el.getAttribute("data-i18n");
      if (k && dict[k]) el.textContent = dict[k];
    });
  }

  document.querySelectorAll("#l-lang-group .l-lang-btn").forEach((btn) => {
    btn.addEventListener("click", () => applyLang(btn.dataset.lang));
  });
  applyLang(currentLang);

  function setPipelineStep(idx) {
    const steps = document.querySelectorAll(".l-pipe-step");
    steps.forEach((el, i) => el.classList.toggle("is-active", i === idx));
    const fill = document.getElementById("pipe-progress-fill");
    if (fill) fill.style.width = `${((idx + 1) / 3) * 100}%`;
    const data = STAGE_DATA[idx] || STAGE_DATA[0];
    const tag = document.getElementById("stage-tag");
    const body = document.getElementById("pipe-stage-body");
    if (tag) tag.textContent = data.tag;
    if (body) {
      body.innerHTML = data.rows
        .map(
          ([k, v]) =>
            `<div class="l-stage-row mono"><span class="l-muted">${k}</span><span>${v}</span></div>`
        )
        .join("");
    }
  }

  document.querySelectorAll(".l-pipe-step").forEach((step) => {
    step.addEventListener("click", () => setPipelineStep(Number(step.dataset.step || 0)));
  });

  const reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!reduceMotion && window.gsap && window.ScrollTrigger) {
    window.gsap.registerPlugin(window.ScrollTrigger);

    if (window.Lenis) {
      const lenis = new window.Lenis({ duration: 1.1, smoothWheel: true });
      lenis.on("scroll", window.ScrollTrigger.update);
      window.gsap.ticker.add((time) => lenis.raf(time * 1000));
      window.gsap.ticker.lagSmoothing(0);
    }

    window.gsap.from(".hero-stagger", {
      y: 18,
      opacity: 0,
      duration: 0.6,
      stagger: 0.08,
      ease: "power3.out",
      clearProps: "transform,opacity",
    });

    const mm = window.gsap.matchMedia();
    mm.add("(min-width: 768px)", () => {
      window.ScrollTrigger.create({
        trigger: "#pipeline",
        start: "top 72px",
        end: "+=700",
        pin: true,
        scrub: 0.4,
        onUpdate: (self) => {
          const idx = Math.min(2, Math.floor(self.progress * 3));
          setPipelineStep(idx);
        },
      });
    });

    window.gsap.from(".l-trig-card", {
      y: 20,
      opacity: 0,
      duration: 0.5,
      stagger: 0.08,
      ease: "power2.out",
      clearProps: "transform,opacity",
      scrollTrigger: { trigger: "#triggers", start: "top 80%", once: true },
    });

    window.gsap.from(".l-price-card", {
      y: 20,
      opacity: 0,
      duration: 0.5,
      stagger: 0.1,
      ease: "power2.out",
      clearProps: "transform,opacity",
      scrollTrigger: { trigger: "#pricing", start: "top 82%", once: true },
    });
  }
})();
