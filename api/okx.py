from typing import Any
from .scheme import API


class OKXAPI(API):
    def __init__(self, token: str | None = None) -> None:
        super().__init__(name="OKX", token=token, api_base_url="https://www.okx.com")

    def get_course(self, currency_from: str, currency_to: str) -> float | None:
        cur_pair = currency_from + "-" + currency_to
        # Docs: https://www.okx.com/docs-v5/en/#rest-api-market-data-get-ticker
        req = self._request_get(f"/api/v5/market/ticker?instId={cur_pair}").get(
            "data", [{}]
        )[0]
        return {
            "price": req.get("bidPx", None),
            "bid": req.get("askPx", None),
            "ask": req.get("last", None),
        }

    def _request_get(self, endpoint: str, params: dict[str, Any] = {}):
        return super()._request_get(endpoint, params)

    def _request_post(self, endpoint: str, body: dict[str, Any] = {}):
        return super()._request_post(endpoint, body)
