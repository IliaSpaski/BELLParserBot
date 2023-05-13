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
from config import Config

CONFIG = Config()
LOGIC = CONFIG.get("logic")
MIN_GREEN_ALERT = LOGIC["min_green_alert"]
MIN_YELLOW_ALERT = LOGIC["min_yellow_alert"]
MIN_RED_ALERT = LOGIC["min_red_alert"]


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
    API_LISTS = [k, h, m, g, b, o, by]  # list with instances of APIs classes
    EXCHANGE_NAMES = [
        "Kucoin",
        "HuobiGlobal",
        "MEXC",
        "GateIO",
        "Binance",
        "OKX",
        "ByBit",
    ]  # list with exchanges' names (the order helps to recover the text message)
    MESSAGE = ""  # string with the return value

    def get_exchange_name(x: dict, results: list[dict]):
        return EXCHANGE_NAMES[results.index(x)]

    for symbol in tokens:
        """
        For each token we get its prices on the exchanges and calculate the profit for each prices pairs
        """
        results = [API.get_course(*symbol) for API in API_LISTS]  # the prices
        prices = [(get_exchange_name(x, results), x, symbol) for x in results]
        # list: [..(exchange_name: str, price: float | None, symbol: str)]
        # iterate through combinations
        for c in itertools.combinations(prices, 2):
            if None in [
                c[0][1]["price"],
                c[1][1]["price"],
            ]:  # if None in prices we can't calculate the profit because at least one exchange doesn't sell it
                continue
            c = list(
                sorted(c, key=lambda x: x[1]["price"])
            )  # this guarantees that price_1 <= price_2 in the pair
            if (
                profit := (c[1][1]["price"] * 100 / c[0][1]["price"])
            ) >= MIN_GREEN_ALERT:  # * 100 for fix non-integer division issues
                ask_bid_diff = (c[1][1]["ask"] - c[0][1]["bid"]) / c[0][1]["bid"] * 100

                price_buy = c[0][1]["price"]
                bid_buy = c[0][1]["bid"]
                ask_buy = c[0][1]["ask"]
                price_sell = c[1][1]["price"]
                bid_sell = c[1][1]["bid"]
                ask_sell = c[1][1]["ask"]
                # Цвета для % в сообщение зеленый 3-5% желтый 5.01-9 % красный 9.01-выше %
                emojis = "🟢🟢🟢" if (MIN_GREEN_ALERT <= profit < MIN_YELLOW_ALERT) else (
                    "🟡🟡🟡" if (MIN_YELLOW_ALERT <= profit < MIN_RED_ALERT) else 
                    "🔴🔴🔴"
                )
                pre_msg = (
                    f"🔔 {'-'.join(c[0][2])} [{profit - 100:.2f}%]  {emojis} \n\n"
                    f"<b>PRICE / BID / ASK</b>\n"
                    f"BUY: {c[0][0]} | {price_buy:.3f}$ / {bid_buy:.3f}$ / {ask_buy:.3f}$\n"
                    f"SELL: {c[1][0]} | {price_sell:.3f}$ / {bid_sell:.3f}$ / {ask_sell:.3f}$\n"
                    f"% разница ASK (SELL) / BID (BUY) для пары цен: [{ask_bid_diff:.2f}%]\n\n"
                )
                MESSAGE += pre_msg

                # MESSAGE += "-" * 5 + f"\n<b>🔔</b> {'-'.join(c[0][2])} [{profit - 100}%] \n\nPRICE / BID / ASK\nBUY: {c[0][0]} | {c[0][1]}$\nSELL: {c[1][0]} | {c[1][1]}$\n\n"

                # MESSAGE += "-" * 5 + f"\n<b>Symbol:</b> {' в сравнении с курсом '.join(c[0][2])}\n<b>Method:</b> {c[0][0]}({c[0][1]}$) -> {c[1][0]}({c[1][1]}$)\n<b>BID/ASK ({c[0][0]}):</b> {c[0][1]['bid']}/{c[0][1]['ask']}\n<b>BID/ASK ({c[1][0]}):</b> {c[1][1]['bid']}/{c[1][1]['ask']}\n<b>Profit:</b> {profit - 100}%\n\n"

    return MESSAGE


def send_tg_message(chat: int, token: str, msg: str) -> None:
    r = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat, "text": msg, "parse_mode": "html"},
    )
    print(r.text)


# send_tg_message(-1001941168480, "6196400766:neverGonnaGiveYouUp", "Ку лох")
