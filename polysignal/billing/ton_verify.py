"""Zero-KYC TON & USDT-TON (Telegram Wallet / TON Space / Tonkeeper) payment verifier via TonAPI v2."""

from __future__ import annotations

from dataclasses import dataclass

import httpx

# Official Tether USD Jetton master on TON (6 decimals)
TON_USDT_MASTER_RAW = (
    "0:b113a994b5024a16719f69139328eb759596c38a25f59028b146fecdc3621dfe"
)


@dataclass(slots=True)
class TonVerificationResult:
    """Outcome of checking TonAPI events for an invoice memo."""

    ok: bool
    amount_usd: float = 0.0
    asset_symbol: str = ""
    tx_id: str = ""
    sender: str = ""
    error: str = ""


class TonPaymentVerifier:
    """Verifies incoming USDT-TON (Jetton) or native TON transfers with an invoice memo."""

    def __init__(
        self,
        recipient_wallet: str,
        tonapi_base_url: str = "https://tonapi.io/v2",
        timeout: float = 12.0,
    ) -> None:
        self.recipient_wallet = recipient_wallet.strip()
        self.tonapi_base_url = tonapi_base_url.rstrip("/")
        self._timeout = timeout

    async def _fetch_ton_usd_rate(self, client: httpx.AsyncClient) -> float:
        resp = await client.get(
            f"{self.tonapi_base_url}/rates",
            params={"tokens": "ton", "currencies": "usd"},
        )
        resp.raise_for_status()
        data = resp.json()
        return float(data["rates"]["TON"]["prices"]["USD"])

    async def verify_invoice_memo(self, memo: str, expected_usd: float) -> TonVerificationResult:
        memo_norm = memo.strip().lower()
        if not memo_norm:
            return TonVerificationResult(ok=False, error="Invoice memo is empty.")

        if len(self.recipient_wallet) < 20:
            return TonVerificationResult(ok=False, error="TON wallet address is not configured.")

        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.get(
                f"{self.tonapi_base_url}/accounts/{self.recipient_wallet}/events",
                params={"limit": 25},
            )
            resp.raise_for_status()
            payload = resp.json()

            events = payload.get("events") or []
            ton_rate: float | None = None
            insufficient_seen: TonVerificationResult | None = None

            for ev in events:
                if not isinstance(ev, dict) or ev.get("in_progress"):
                    continue
                event_id = str(ev.get("event_id") or "")
                account_raw = str((ev.get("account") or {}).get("address") or "").lower()

                for act in ev.get("actions") or []:
                    if not isinstance(act, dict) or act.get("status") != "ok":
                        continue
                    act_type = act.get("type")

                    if act_type == "JettonTransfer":
                        jt = act.get("JettonTransfer") or {}
                        jetton = jt.get("jetton") or {}
                        jetton_addr = str(jetton.get("address") or "").lower()
                        if jetton_addr != TON_USDT_MASTER_RAW:
                            continue
                        rec_addr = str((jt.get("recipient") or {}).get("address") or "").lower()
                        if account_raw and rec_addr != account_raw:
                            continue
                        comment = str(jt.get("comment") or "").lower()
                        if memo_norm not in comment:
                            continue

                        decimals = int(jetton.get("decimals") or 6)
                        try:
                            usd_amt = int(jt.get("amount") or 0) / (10**decimals)
                        except (TypeError, ValueError):
                            continue
                        sender = str((jt.get("sender") or {}).get("address") or "")
                        if usd_amt + 0.05 >= expected_usd:
                            return TonVerificationResult(
                                ok=True,
                                amount_usd=usd_amt,
                                asset_symbol="USDT-TON",
                                tx_id=f"ton:{event_id}",
                                sender=sender,
                            )
                        insufficient_seen = TonVerificationResult(
                            ok=False,
                            amount_usd=usd_amt,
                            asset_symbol="USDT-TON",
                            sender=sender,
                            error=f"Insufficient USDT-TON payment: received ${usd_amt:.2f}, expected ${expected_usd:.2f}.",
                        )

                    elif act_type == "TonTransfer":
                        tt = act.get("TonTransfer") or {}
                        rec_addr = str((tt.get("recipient") or {}).get("address") or "").lower()
                        if account_raw and rec_addr != account_raw:
                            continue
                        comment = str(tt.get("comment") or "").lower()
                        if memo_norm not in comment:
                            continue

                        if ton_rate is None:
                            ton_rate = await self._fetch_ton_usd_rate(client)
                        try:
                            ton_amt = int(tt.get("amount") or 0) / 1_000_000_000.0
                        except (TypeError, ValueError):
                            continue
                        usd_amt = ton_amt * ton_rate
                        sender = str((tt.get("sender") or {}).get("address") or "")
                        if usd_amt + 0.05 >= expected_usd:
                            return TonVerificationResult(
                                ok=True,
                                amount_usd=usd_amt,
                                asset_symbol="TON",
                                tx_id=f"ton:{event_id}",
                                sender=sender,
                            )
                        insufficient_seen = TonVerificationResult(
                            ok=False,
                            amount_usd=usd_amt,
                            asset_symbol="TON",
                            sender=sender,
                            error=f"Insufficient TON payment: received ~${usd_amt:.2f} ({ton_amt:.2f} TON), expected ${expected_usd:.2f}.",
                        )

        if insufficient_seen is not None:
            return insufficient_seen
        return TonVerificationResult(
            ok=False,
            error=f"Payment with comment '{memo}' not found yet. Wait 5–10 seconds and tap Check TON Payment again.",
        )
