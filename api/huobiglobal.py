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
        
        # # Укажите свой API-ключ и секретный ключ
        # ACCESS_KEY = 'hrf5gdfghe-de57377c-cd0e5655-3bf0e'
        # SECRET_KEY = 'ваш секретный ключ'
        
        # # Определите параметры запроса
        # symbol = 'ethusdt'  # валютная пара
        # amount = '1'  # сумма вывода
        
        # # Создайте словарь с параметрами запроса
        # params = {
        #     'account-id': 'ваш account-id',
        #     'address': 'ваш адрес ETH-кошелька',
        #     'amount': amount,
        #     'currency': 'eth',
        #     'fee-currency': 'usdt',
        #     'chain': 'eth',
        #     'network': 'erc20',
        # }
        
        # # Отсортируйте параметры в алфавитном порядке
        # params_sorted = sorted(params.items(), key=lambda x: x[0])
        
        # # Соберите строку запроса
        # query_string = '&'.join([f'{p[0]}={p[1]}' for p in params_sorted])
        
        # # Сформируйте подпись
        # timestamp = str(int(time.time() * 1000))
        # payload = f'{timestamp}\n{query_string}'
        # signature = hmac.new(SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()
        
        # # Сформируйте заголовки запроса
        # headers = {
        #     'Content-Type': 'application/json',
        #     'User-Agent': 'Mozilla/5.0',
        #     'ACCESS-KEY': ACCESS_KEY,
        #     'ACCESS-SIGNATURE': signature,
        #     'ACCESS-TIMESTAMP': timestamp,
        # }
        
        # # Выполните запрос к API
        # url = f'https://api.huobi.pro/v2/account/withdraw'
        # response = requests.post(url, headers=headers, data=json.dumps(params))
        
        # # Обработайте ответ от API
        # response_json = json.loads(response.text)
        # if response_json['status'] == 'ok':
        #     fee = response_json['data']['transaction_fee']
        #     print(f'Комиссия на вывод: {fee} ETH')
        # else:
        #     print(response_json['err-msg'])



        return {
            "price": float(price) if price is not None else None,
            "bid": float(bid) if price is not None else None,
            "ask": float(ask) if price is not None else None,
        }

    def _request_get(self, endpoint: str, params: dict[str, Any] = {}):
        return super()._request_get(endpoint, params)

    def _request_post(self, endpoint: str, body: dict[str, Any] = {}):
        return super()._request_post(endpoint, body)
