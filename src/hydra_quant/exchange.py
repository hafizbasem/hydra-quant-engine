"""Zero-Dependency Binance Spot & Testnet REST Connector (Dry-Run First)."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass

from hydra_quant.backtest import Candle

SPOT_BASE = "https://api.binance.com"
TESTNET_BASE = "https://testnet.binance.vision"


@dataclass(frozen=True)
class OrderPreview:
    endpoint: str
    symbol: str
    side: str
    quantity: float
    price: float
    testnet: bool
    signed: bool
    query_preview: str


class BinanceRestClient:
    """Stdlib-only Binance REST client supporting public OHLCV fetch and signed Testnet previews."""

    def __init__(
        self,
        api_key: str | None = None,
        api_secret: str | None = None,
        testnet: bool = True,
    ) -> None:
        self.api_key = api_key if api_key is not None else os.environ.get("BINANCE_API_KEY", "")
        self.api_secret = (
            api_secret if api_secret is not None else os.environ.get("BINANCE_API_SECRET", "")
        )
        self.testnet = testnet
        self.base_url = TESTNET_BASE if testnet else SPOT_BASE

    def sign_params(self, params: dict[str, object]) -> str:
        query = urllib.parse.urlencode(params)
        if not self.api_secret:
            return query
        sig = hmac.new(
            self.api_secret.encode("utf-8"), query.encode("utf-8"), hashlib.sha256
        ).hexdigest()
        return f"{query}&signature={sig}"

    def build_limit_order_preview(
        self, symbol: str, side: str, quantity: float, price: float
    ) -> OrderPreview:
        clean_sym = symbol.replace("/", "").upper()
        params = {
            "symbol": clean_sym,
            "side": side.upper(),
            "type": "LIMIT",
            "timeInForce": "GTC",
            "quantity": f"{quantity:.6f}",
            "price": f"{price:.2f}",
            "timestamp": int(time.time() * 1000),
        }
        qs = self.sign_params(params)
        return OrderPreview(
            endpoint=f"{self.base_url}/api/v3/order/test",
            symbol=clean_sym,
            side=side.upper(),
            quantity=quantity,
            price=price,
            testnet=self.testnet,
            signed=bool(self.api_secret),
            query_preview=qs,
        )

    def fetch_klines(self, symbol: str = "BTCUSDT", interval: str = "1h", limit: int = 120) -> list[Candle]:
        clean_sym = symbol.replace("/", "").upper()
        url = f"{self.base_url}/api/v3/klines?symbol={clean_sym}&interval={interval}&limit={limit}"
        req = urllib.request.Request(url, headers={"User-Agent": "hydra-quant-engine/3.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        return [
            Candle(
                timestamp=int(row[0]) // 1000,
                open=float(row[1]),
                high=float(row[2]),
                low=float(row[3]),
                close=float(row[4]),
                volume=float(row[5]),
            )
            for row in raw
        ]
