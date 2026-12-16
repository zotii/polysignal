"""Application configuration loaded from environment / .env."""

from __future__ import annotations

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for PolySignal."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Telegram Bot
    telegram_bot_token: str = ""
    owner_telegram_ids: str = ""

    # Funnel Channels
    free_channel_id: str = ""
    pro_channel_id: str = ""
    free_channel_delay_seconds: int = 300

    # Optional default Discord B2B webhook
    default_discord_webhook_url: str = ""

    # Self-Custodial Non-KYC Polygon USDC & TON Checkout
    polygon_wallet_address: str = "0x0000000000000000000000000000000000000000"
    polygon_rpc_url: str = "https://polygon-bor-rpc.publicnode.com"
    ton_wallet_address: str = ""
    tonapi_base_url: str = "https://tonapi.io/v2"

    # Pricing (USDC)
    price_pro_monthly_usdc: float = 9.0
    price_pro_weekly_usdc: float = 4.0
    price_server_monthly_usdc: float = 29.0

    # Polymarket Detection Thresholds
    trade_poll_interval_seconds: int = 12
    min_trade_fetch_usdc: float = 2500.0
    fresh_wallet_min_usdc: float = 3000.0
    fresh_wallet_max_age_hours: float = 72.0
    fresh_wallet_max_activities: int = 12
    fresh_wallet_max_markets: int = 3

    smart_wallet_min_usdc: float = 2000.0
    smart_wallet_min_positions: int = 5
    smart_wallet_min_win_rate: float = 0.60
    smart_wallet_min_total_pnl_usdc: float = 5000.0

    whale_conviction_min_usdc: float = 15000.0

    # Anti-noise probability guardrails
    min_signal_price: float = 0.04
    max_signal_price: float = 0.92

    # Odds Spike WebSocket Detector
    enable_websocket_spikes: bool = True
    ws_top_markets_count: int = 60
    spike_window_seconds: int = 60
    spike_min_delta: float = 0.05
    spike_cooldown_seconds: int = 600

    # Telegram Mini App (WebApp)
    webapp_enabled: bool = True
    webapp_host: str = "127.0.0.1"
    webapp_port: int = 8080
    webapp_url: str = ""
    webapp_dev_fallback: bool = True

    # Storage & Logging
    db_path: str = "data/polysignal.db"
    log_level: str = "INFO"

    @field_validator("polygon_wallet_address")
    @classmethod
    def _normalize_wallet(cls, value: str) -> str:
        return value.strip().lower()

    @property
    def owner_ids_set(self) -> set[int]:
        """Parse comma-separated Telegram owner IDs into a set of ints."""
        result: set[int] = set()
        for raw in self.owner_telegram_ids.split(","):
            raw = raw.strip()
            if raw.lstrip("-").isdigit():
                result.add(int(raw))
        return result
