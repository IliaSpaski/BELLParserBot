from typing import Any
from .scheme import API


class ByBitAPI(API):
    def __init__(self, token: str | None = None) -> None:
        super().__init__(
            name="ByBit", token=token, api_base_url="https://api.bybit.com"
        )

    def get_course(self, currency_from: str, currency_to: str) -> float | None:
        # Docs: https://bybit-exchange.github.io/docs/v5/market/tickers
        cur_pair = currency_from + currency_to
        req = (
            self._request_get(
                f"/v5/market/tickers", {"symbol": cur_pair, "category": "inverse"}
            )
            .get("result", {})
            .get("list", [{}])
        )[0]

        return {
            "price": float(req.get("lastPrice", None)),
            "bid": req.get("bid1Price", None),
            "ask": req.get("ask1Price", None),
        }

    def _request_get(self, endpoint: str, params: dict[str, Any] = {}):
        return super()._request_get(endpoint, params)

    def _request_post(self, endpoint: str, body: dict[str, Any] = {}):
        return super()._request_post(endpoint, body)
