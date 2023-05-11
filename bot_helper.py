"""
File with bot helpers functions


"""


from api import (
    KucoinAPI,
    HuobiGlobalAPI,
    MEXCAPI,
    GateIoAPI,
    BinanceAPI,
    OKXAPI,
    ByBitAPI,
)
from datetime import datetime


k = KucoinAPI()
h = HuobiGlobalAPI()
m = MEXCAPI()
g = GateIoAPI()
b = BinanceAPI()
o = OKXAPI()
by = ByBitAPI()


def beautify(raw_res: dict[str, float | None]) -> str:
    return f"{raw_res['price']} | {raw_res['ask']} | {raw_res['bid']}"


def get_pair(symbol: list[str]) -> str:
    try:
        res = f"<b>Курс {'-'.join(symbol)} на биржах:</b>" + "\n"
        res += "<u>Биржа</u> | <u>Price</u> | <u>Ask</u> | <u>Bid</u>" + "\n"
        res += f"Kucoin         | {beautify(k.get_course(*symbol))}" + "\n"
        res += f"HuobiGlobal | {beautify(h.get_course(*symbol))}" + "\n"
        res += f"MEXC           | {beautify(m.get_course(*symbol))}" + "\n"
        res += f"GateIo         | {beautify(g.get_course(*symbol))}" + "\n"
        res += f"Binance        | {beautify(b.get_course(*symbol))}" + "\n"
        res += f"OKX            | {beautify(o.get_course(*symbol))}" + "\n"
        res += f"ByBit          | {beautify(by.get_course(*symbol))}"
        res += f"\n<b>Последнее обновление: </b>{datetime.now().strftime('%H:%M:%S')}"
        return res
    except Exception as e:
        # raise e
        return "🔴 Ошибка"