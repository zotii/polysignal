"""Zero-KYC Polygon USDC / USDC.e transaction receipt verifier via JSON-RPC."""

from __future__ import annotations

import re
from dataclasses import dataclass

import httpx

# Official Polygon PoS USDC contracts (6 decimals)
POLYGON_USDC_CONTRACTS: dict[str, str] = {
    "0x3c499c542cef5e3811e1192ce70d8cc03d5c3359": "USDC",
    "0x2791bca1f2de4661ed88a30c99a7a9449aa84174": "USDC.e",
}

ERC20_TRANSFER_TOPIC = (
    "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
)
_TX_HASH_RE = re.compile(r"^0x[0-9a-fA-F]{64}$")
_WALLET_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")


@dataclass(slots=True)
class VerificationResult:
    """Outcome of checking a Polygon USDC transaction receipt."""

    ok: bool
    amount_usdc: float = 0.0
    token_symbol: str = ""
    sender: str = ""
    error: str = ""


def _pad_address_topic(address: str) -> str:
    clean = address.lower().removeprefix("0x")
    return "0x" + ("0" * 24) + clean


class PolygonUSDCVerifier:
    """Verifies direct USDC/USDC.e transfers on Polygon without any 18+ KYC gateway."""

    def __init__(self, rpc_url: str, recipient_wallet: str, timeout: float = 12.0) -> None:
        self.rpc_url = rpc_url
        self.recipient_wallet = recipient_wallet.strip().lower()
        self._timeout = timeout

    async def verify_tx(self, tx_hash: str, expected_usdc: float) -> VerificationResult:
        tx_norm = tx_hash.strip()
        if not _TX_HASH_RE.match(tx_norm):
            return VerificationResult(ok=False, error="Invalid transaction hash format (expected 0x + 64 hex chars).")

        if not _WALLET_RE.match(self.recipient_wallet) or self.recipient_wallet == "0x" + "0" * 40:
            return VerificationResult(ok=False, error="Merchant Polygon wallet address is not configured.")

        payload = {
            "jsonrpc": "2.0",
            "method": "eth_getTransactionReceipt",
            "params": [tx_norm],
            "id": 1,
        }
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.post(self.rpc_url, json=payload)
            resp.raise_for_status()
            data = resp.json()

        if "error" in data and data["error"]:
            return VerificationResult(ok=False, error=f"Polygon RPC error: {data['error']}")

        receipt = data.get("result")
        if not receipt:
            return VerificationResult(
                ok=False,
                error="Transaction not found or still pending. Wait 5–10 seconds and try /verify again.",
            )

        if receipt.get("status") != "0x1":
            return VerificationResult(ok=False, error="Transaction failed on-chain (status != 0x1).")

        target_topic = _pad_address_topic(self.recipient_wallet)
        total_micro = 0
        matched_symbol = ""
        sender = ""

        for log in receipt.get("logs", []):
            contract = str(log.get("address") or "").lower()
            symbol = POLYGON_USDC_CONTRACTS.get(contract)
            if not symbol:
                continue

            topics = [str(t).lower() for t in (log.get("topics") or [])]
            if len(topics) < 3:
                continue
            if topics[0] != ERC20_TRANSFER_TOPIC:
                continue
            if topics[2] != target_topic:
                continue

            raw_data = str(log.get("data") or "0x0")
            try:
                amount_units = int(raw_data, 16)
            except ValueError:
                continue
            total_micro += amount_units
            matched_symbol = symbol
            sender = "0x" + topics[1][-40:]

        amount_usdc = total_micro / 1_000_000.0
        if amount_usdc <= 0:
            return VerificationResult(
                ok=False,
                error="No Polygon USDC/USDC.e transfer to the merchant wallet was found in this transaction.",
            )

        if amount_usdc + 0.01 < expected_usdc:
            return VerificationResult(
                ok=False,
                amount_usdc=amount_usdc,
                token_symbol=matched_symbol,
                sender=sender,
                error=f"Insufficient payment: received ${amount_usdc:.2f} {matched_symbol}, expected ${expected_usdc:.2f}.",
            )

        return VerificationResult(
            ok=True,
            amount_usdc=amount_usdc,
            token_symbol=matched_symbol,
            sender=sender,
        )
