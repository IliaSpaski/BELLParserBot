from typing import Any
from .scheme import API


class GateIoAPI(API):
    def __init__(self, token: str | None = None) -> None:
        super().__init__(
            name="GateIo", token=token, api_base_url="https://api.gateio.ws"
        )

    def get_course(self, currency_from: str, currency_to: str) -> float | None:
        cur_pair = currency_from + "_" + currency_to
        # Docs: https://www.gate.io/docs/developers/apiv4/en/#get-details-of-a-specifc-currency-pair
        req = self._request_get(f"/api/v4/spot/tickers?currency_pair={cur_pair}")
        req = (len(req) > 0 and "message" not in req and req[0]) or {}
        bid = req.get("highest_bid", None)
        ask = req.get("lowest_ask", None)
        price = req.get("last", None)
        return {
            "price": float(price) if price is not None else None,
            "bid": float(bid) if price is not None else None,
            "ask": float(ask) if price is not None else None,
        }

    def _request_get(self, endpoint: str, params: dict[str, Any] = {}):
        return super()._request_get(endpoint, params)

    def _request_post(self, endpoint: str, body: dict[str, Any] = {}):
        return super()._request_post(endpoint, body)
