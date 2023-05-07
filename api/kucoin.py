from typing import Any
from .scheme import API


class KucoinAPI(API):
    def __init__(self, token: str | None = None) -> None:
        super().__init__(
            name="Kucoin", token=token, api_base_url="https://api.kucoin.com"
        )

    def get_course(self, currency_from: str, currency_to: str) -> float | None:
        cur_pair = currency_from + "-" + currency_to
        # Docs: https://docs.kucoin.com/#get-symbols-list
        # {'code': '200000', 'data': None}
        req = self._request_get(
            f"/api/v1/market/orderbook/level1?symbol={cur_pair}"
        ).get("data", {})
        req = req or {}
        price = req.get("price", None)
        bid = req.get("bestBid", None)
        ask = req.get("bestAsk", None)
        return {
            "price": float(price) if price is not None else None,
            "bid": float(bid) if price is not None else None,
            "ask": float(ask) if price is not None else None,
        }

    def _request_get(self, endpoint: str, params: dict[str, Any] = {}):
        return super()._request_get(endpoint, params)

    def _request_post(self, endpoint: str, body: dict[str, Any] = {}):
        return super()._request_post(endpoint, body)
