from typing import Any
from .scheme import API


class BinanceAPI(API):
    def __init__(self, token: str | None = None) -> None:
        super().__init__(
            name="Binance", token=token, api_base_url="https://api.binance.com"
        )

    def get_course(self, currency_from: str, currency_to: str) -> float | None:
        cur_pair = currency_from + currency_to
        # Docs: https://binance-docs.github.io/apidocs/spot/en/#symbol-price-ticker
        req = self._request_get(f"/api/v3/ticker/bookTicker?symbol={cur_pair}")
        bid = req.get("bidPrice", None)
        ask = req.get("askPrice", None)
        # Docs: https://binance-docs.github.io/apidocs/spot/en/#24hr-ticker-price-change-statistics
        price = self._request_get(f"/api/v3/ticker/price?symbol={cur_pair}").get(
            "price", None
        )
        return {
            "price": float(price) if price is not None else None,
            "bid": float(bid) if price is not None else None,
            "ask": float(ask) if price is not None else None,
        }

    def _request_get(self, endpoint: str, params: dict[str, Any] = {}):
        return super()._request_get(endpoint, params)

    def _request_post(self, endpoint: str, body: dict[str, Any] = {}):
        return super()._request_post(endpoint, body)
