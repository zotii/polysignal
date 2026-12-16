# PolySignal — План запуску без бюджету і без KYC (UA)

## 1. Налаштування за 10 хвилин
1. **Створи бота в Telegram (`@BotFather`):**
   - Команда `/newbot` -> назва типу `PolySignal Alerts`, юзернейм типу `@polysignal_alerts_bot`.
   - Скопіюй токен у `.env` -> `TELEGRAM_BOT_TOKEN=...`.
   - Дізнайся свій Telegram ID через `@userinfobot` і впиши в `OWNER_TELEGRAM_IDS=...` (відкриє адмінку `/admin` і `/grant`).
2. **Створи 2 канали в Telegram для воронки:**
   - **Публічний канал** (наприклад `@polysignal_free`) — додай туди бота адміном з правом постити. Впиши його `@username` або числовий `-100...` ID у `FREE_CHANNEL_ID`. Сюди сипатимуться сигнали з **затримкою 5 хвилин** + кнопка переходу в Pro.
   - **Закритий Pro-канал** (опційно, якщо не хочеш тільки ЛС) -> ID в `PRO_CHANNEL_ID`.
3. **Гаманець Polygon для прийому оплати (0% KYC):**
   - Підійде будь-який твій некастодіальний гаманець (MetaMask / Phantom / Trust Wallet / Rabby), де є мережа **Polygon**.
   - Впиши адресу `0x...` у `POLYGON_WALLET_ADDRESS` в `.env`. Бот сам перевіряє транзакції `USDC` і `USDC.e` у мережі Polygon за хешем `/verify 0x...`.

## 2. Запуск на ПК або дешевому VPS (~€4–€5/міс)
Локально для тесту:
```powershell
Copy-Item C:\Users\taras\.gemini\antigravity\scratch\polysignal\.env.example C:\Users\taras\.gemini\antigravity\scratch\polysignal\.env
# заповни .env
C:\Users\taras\.gemini\antigravity\scratch\polysignal\.venv\Scripts\python.exe C:\Users\taras\.gemini\antigravity\scratch\polysignal\main.py
```
Для 24/7 роботи підійде будь-який мінімальний Linux VPS (1–2 GB RAM достатньо, проксі не потрібні).

## 3. Органічний трафік за $0 (без холодних ЛС)
Не пиши людям у ЛС «купи бота» — викладай **докази угод**:
1. **X (Twitter) + TikTok / Reels:**
   - Коли бот ловить жирного інсайдера (`FRESH_INSIDER` з Score `85+`), тисни в боті кнопку **`PNG Receipt Card`** (або `/card <id>`).
   - Якщо через пару годин новина вийшла і коефіцієнт полетів вгору (напр. з `22¢` на `74¢`), публікуєш пост/кліп:
     - *«A fresh Polymarket wallet dropped $18,500 on YES at 22¢ 3 hours before the news. Now 74¢. Free 5m-delayed feed in bio (`@polysignal_free`).»*
2. **Discord B2B ($29/міс за сервер):**
   - У твоїх же постах/каналі вказуй: *«Want this live feed inside your crypto/betting Discord? $29/mo via `/upgrade` -> `/setwebhook`»*. Один Discord-адмін дорівнює трьом роздрібним підписникам.
