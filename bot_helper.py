import requests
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
from tokens import tokens
from datetime import datetime
import itertools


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
        res += f"Kucoin           | {beautify(k.get_course(*symbol))}" + "\n"
        res += f"HuobiGlobal | {beautify(h.get_course(*symbol))}" + "\n"
        res += f"MEXC             | {beautify(m.get_course(*symbol))}" + "\n"
        res += f"GateIo           | {beautify(g.get_course(*symbol))}" + "\n"
        res += f"Binance          | {beautify(b.get_course(*symbol))}" + "\n"
        res += f"OKX              | {beautify(o.get_course(*symbol))}" + "\n"
        res += f"ByBit            | {beautify(by.get_course(*symbol))}"
        res += f"\n<b>Последнее обновление: </b>{datetime.now().strftime('%H:%M:%S')}"
        return res
    except Exception as e:
        # raise e
        return "🔴 Ошибка"
    

def get_mail_message() -> str:
    API_LISTS = [k, h, m, g, b, o, by] # list with instances of APIs classes
    EXCHANGE_NAMES = ["Kucoin", "HuobiGlobal", "MEXC", "GateIO", "Binance", "OKX", "ByBit"] # list with exchanges' names (the order helps to recover the text message)
    MESSAGE = "" # string with the return value

    def get_exchange_name(x: dict, results: list[dict]):
        return EXCHANGE_NAMES[results.index(x)]
    
    for symbol in tokens:
        """
        For each token we get its prices on the exchanges and calculate the profit for each prices pairs
        """
        results = [API.get_course(*symbol) for API in API_LISTS] # the prices
        prices = [(get_exchange_name(x, results), x, symbol) for x in results]
        # list: [..(exchange_name: str, price: float | None, symbol: str)]
        # iterate through combinations
        for c in itertools.combinations(prices, 2):
            if None in [c[0][1]["price"], c[1][1]["price"]]: # if None in prices we can't calculate the profit because at least one exchange doesn't sell it
                continue
            c = list(sorted(c, key=lambda x: x[1]["price"])) # this guarantees that price_1 <= price_2 in the pair
            if (profit := (c[1][1]["price"] * 100 / c[0][1]["price"])) >= 103: # * 100 for fix non-integer division issues
                # Вычислить разницу между bid и ask для каждой биржи по формуле (ask - bid) / ask * 100.
                ask_bid_diff = (c[1][1]["ask"] - c[0][1]["bid"]) / c[0][1]["bid"] * 100
                # Удалены скобочки {'price': 1.27824e-06, 'bid': 1.3065e-06, 'ask': 1.3084e-06}$   Нужный формат - PRICE / BID / ASK
                Price_Buy = c[0][1]["price"]
                Bid_Buy = c[0][1]["bid"]
                Ask_Buy = c[0][1]["ask"]
                Price_Sell = c[1][1]["price"]
                Bid_Sell = c[1][1]["bid"]
                Ask_Sell = c[1][1]["ask"]
                # Цвета для % в сообщение зеленый 3-5% желтый 5.01-9 % красный 9.01-выше %
                if 103 <= profit < 105:
                    MESSAGE += "-" * 5 + f"\n<b>🔔</b> {'-'.join(c[0][2])} [{profit - 100:.2f}%]  🟢🟢🟢 \n\nPRICE / BID / ASK\nBUY: {c[0][0]} | {Price_Buy:.3f}$ / {Bid_Buy:.3f}$ / {Ask_Buy:.3f}$\nSELL: {c[1][0]} | {Price_Sell:.3f}$ / {Bid_Sell:.3f}$ / {Ask_Sell:.3f}$\n% разница ASK (SELL) / BID (BUY) для пары цен: [{ask_bid_diff:.2f}%]\n\n"
                elif 105 <= profit < 109:
                    MESSAGE += "-" * 5 + f"\n<b>🔔</b> {'-'.join(c[0][2])} [{profit - 100:.2f}%]  🟡🟡🟡 \n\nPRICE / BID / ASK\nBUY: {c[0][0]} | {Price_Buy:.3f}$ / {Bid_Buy:.3f}$ / {Ask_Buy:.3f}$\nSELL: {c[1][0]} | {Price_Sell:.3f}$ / {Bid_Sell:.3f}$ / {Ask_Sell:.3f}$\n% разница ASK (SELL) / BID (BUY) для пары цен: [{ask_bid_diff:.2f}%]\n\n"
                elif 109 <= profit:   
                    MESSAGE += "-" * 5 + f"\n<b>🔔</b> {'-'.join(c[0][2])} [{profit - 100:.2f}%]  🔴🔴🔴 \n\nPRICE / BID / ASK\nBUY: {c[0][0]} | {Price_Buy:.3f}$ / {Bid_Buy:.3f}$ / {Ask_Buy:.3f}$\nSELL: {c[1][0]} | {Price_Sell:.3f}$ / {Bid_Sell:.3f}$ / {Ask_Sell:.3f}$\n% разница ASK (SELL) / BID (BUY) для пары цен: [{ask_bid_diff:.2f}%]\n\n"
                 
                # MESSAGE += "-" * 5 + f"\n<b>🔔</b> {'-'.join(c[0][2])} [{profit - 100}%] \n\nPRICE / BID / ASK\nBUY: {c[0][0]} | {c[0][1]}$\nSELL: {c[1][0]} | {c[1][1]}$\n\n"

                # MESSAGE += "-" * 5 + f"\n<b>Symbol:</b> {' в сравнении с курсом '.join(c[0][2])}\n<b>Method:</b> {c[0][0]}({c[0][1]}$) -> {c[1][0]}({c[1][1]}$)\n<b>BID/ASK ({c[0][0]}):</b> {c[0][1]['bid']}/{c[0][1]['ask']}\n<b>BID/ASK ({c[1][0]}):</b> {c[1][1]['bid']}/{c[1][1]['ask']}\n<b>Profit:</b> {profit - 100}%\n\n"
    

    return MESSAGE


def send_tg_message(chat: int, token: str, msg: str) -> None:
    r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json={
        "chat_id": chat,
        "text": msg,
        "parse_mode": "html"
    })
    print(r.text)

# send_tg_message(-1001941168480, "6196400766:neverGonnaGiveYouUp", "Ку лох")