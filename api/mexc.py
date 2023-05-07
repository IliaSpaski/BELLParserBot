from typing import Any
from .scheme import API


class MEXCAPI(API):
    def __init__(self, token: str | None = None) -> None:
        super().__init__(name="MEXC", token=token, api_base_url="https://api.mexc.com")

    def get_course(self, currency_from: str, currency_to: str) -> float | None:
        cur_pair = currency_from + currency_to
        # Docs: https://mxcdevelop.github.io/apidocs/spot_v3_en/#kline-candlestick-data
        req = self._request_get("/api/v3/avgPrice", {"symbol": cur_pair})
        price = req.get("price", None)
        # Docs: https://mxcdevelop.github.io/apidocs/spot_v3_en/#individual-symbol-book-ticker-streams
        req1 = self._request_get("/api/v3/depth", {"symbol": cur_pair})
        bid = req1.get("bids", [[None]])[0][0]
        ask = req1.get("asks", [[None]])[0][0]
        return {
            "price": float(price) if price is not None else None,
            "bid": float(bid) if price is not None else None,
            "ask": float(ask) if price is not None else None,
        }

    def _request_get(self, endpoint: str, params: dict[str, Any] = {}):
        return super()._request_get(endpoint, params)

    def _request_post(self, endpoint: str, body: dict[str, Any] = {}):
        return super()._request_post(endpoint, body)
