"""
Test algorithm file


"""


from tokens import tokens
from itertools import combinations
from .api import (
    KucoinAPI,
    HuobiGlobalAPI,
    MEXCAPI,
    GateIoAPI,
    BinanceAPI,
    OKXAPI,
    ByBitAPI,
)


k = KucoinAPI()
h = HuobiGlobalAPI()
m = MEXCAPI()
g = GateIoAPI()
b = BinanceAPI()
o = OKXAPI()
by = ByBitAPI()

API_LISTS = [k, h, m, g, b, o, by]
EXCHANGE_NAMES = ["Kucoin", "HuobiGlobal", "MEXC", "GateIO", "Binance", "OKX", "ByBit"]


def get_exchange_name(x: dict, results: list[dict]) -> str:
    index = results.index(x)
    if x["price"] is not None:
        return EXCHANGE_NAMES[index]
    return ""


for symbol in tokens:
    results = [API.get_course(*symbol) for API in API_LISTS]
    prices = [(get_exchange_name(x, results), x["price"], symbol) for x in results]
    # list: [..(exchange_name: str, price: float | None, symbol: str)]
    # iterate through combinations
    for c in combinations(prices, 2):
        if None in [c[0][1], c[1][1]]:
            # at least one price is not defined
            continue
        c = list(sorted(c, key=lambda x: x[1]))
        if c[1][1] * 100 / c[0][1] >= 103:
            print(c, symbol)
