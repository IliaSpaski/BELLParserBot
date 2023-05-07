from typing import Any
from .scheme import API


class HuobiGlobalAPI(API):
    def __init__(self, token: str | None = None) -> None:
        super().__init__(
            name="HuobiGlobal",
            token=token,
            api_base_url="https://api.huobi.pro/market/",
        )

    def get_course(self, currency_from: str, currency_to: str) -> float | None:
        cur_pair = (currency_from + currency_to).lower()
        # Docs: https://huobiapi.github.io/docs/spot/v1/en/#get-the-last-trade
        req = (
            self._request_get("trade", {"symbol": cur_pair})
            .get("tick", {})
            .get("data", [{}])[0]
        )
        price = req.get("price", None)
        # Docs: https://huobiapi.github.io/docs/spot/v1/en/#get-market-depth
        req1 = self._request_get(
            "depth", {"symbol": cur_pair, "depth": 5, "type": "step0"}
        ).get("tick", {})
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
