import requests
import threading
import itertools
import time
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
from decimal import Decimal
from config import Config


# Constants
CONFIG = Config()
LOGIC = CONFIG.get("logic")
MIN_GREEN_ALERT = LOGIC["min_green_alert"]
MIN_YELLOW_ALERT = LOGIC["min_yellow_alert"]
MIN_RED_ALERT = LOGIC["min_red_alert"]

TG = CONFIG.get("telegram")
MASTERS = TG["masters"]
TOKEN = TG["token"]
LOG_CHAT = TG["log_chat"]
CHAT = TG["chat"]


k = KucoinAPI()
h = HuobiGlobalAPI()
m = MEXCAPI()
g = GateIoAPI()
b = BinanceAPI()
o = OKXAPI()
by = ByBitAPI()

API_LIST = [k, h, m, g, b, o, by]  # list with instances of APIs classes
EXCHANGE_NAMES = [
    "Kucoin",
    "HuobiGlobal",
    "MEXC",
    "GateIO",
    "Binance",
    "OKX",
    "ByBit",
]  # list with exchanges' names (the order helps to recover the text message)


def beautify(raw_res: dict[str, float | None]) -> str:
    """Beautify the line of the currencies values output"""
    return f"{raw_res['price']} | {raw_res['ask']} | {raw_res['bid']}"


def get_pair(symbol: list[str]) -> str:
    """Function to get and format the output about profit in exchanging a pair of currencies"""
    try:
        res = f"<b>Курс {'-'.join(symbol)} на биржах:</b>" + "\n"
        res += "<u>Биржа</u> | <u>Price</u> | <u>Ask</u> | <u>Bid</u> | <u>Разница в % от мин price по бирже</u>" + "\n"

        # get the minimum Price among all exchanges
        price_list = [exchange.get_course(*symbol)["price"] for exchange in API_LIST]
        min_price = min([p for p in price_list if p is not None])

        # calculate the Price difference for each exchange
        price_diff_list = [(p - min_price) / min_price * 100 if p is not None else None for p in price_list]

        # add mark for the minimum and maximum price difference
        min_price_diff = min([pd for pd in price_diff_list if pd is not None])
        max_price_diff = max([pd for pd in price_diff_list if pd is not None])
        for i, pd in enumerate(price_diff_list):
            if pd == min_price_diff:
                price_diff_list[i] = f"{pd} (MIN)"
            elif pd == max_price_diff:
                price_diff_list[i] = f"{pd} (MAX)"
            else:
                price_diff_list[i] = str(pd)

        res += (
            f'{"Kucoin": <15}' + f"| {beautify(k.get_course(*symbol))} | ({price_diff_list[0]})%" + "\n"
            f'{"HuobiGlobal": <15}' + f"| {beautify(h.get_course(*symbol))} | ({price_diff_list[1]})%" + "\n"
            f'{"MEXC": <15}' + f"| {beautify(m.get_course(*symbol))} | ({price_diff_list[2]})%" + "\n"
            f'{"GateIO": <15}' + f"| {beautify(g.get_course(*symbol))} | ({price_diff_list[3]})%" + "\n"
            f'{"Binance": <15}' + f"| {beautify(b.get_course(*symbol))} | ({price_diff_list[4]})%" + "\n"
            f'{"OKX": <15}' + f"| {beautify(o.get_course(*symbol))} | ({price_diff_list[5]})%" + "\n"
            f'{"ByBit": <15}' + f"| {beautify(by.get_course(*symbol))} | ({price_diff_list[6]})%" + "\n"
            f"<b>Последнее обновление: </b>{datetime.now().strftime('%H:%M:%S')}"
        )
        return res
    except Exception as a:
        a = ""
        # raise e
        res = f"\n🔴 Ошибка {a}\n<b>Последнее обновление: </b>{datetime.now().strftime('%H:%M:%S')}"
        return res


def process_token(token):
    """
    For each token, we get its prices on the exchanges and calculate the profit for each price pair
    """
    MESSAGE = ""  # list to store the results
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

    # Rest of the code for processing prices and creating the message

    def get_exchange_name(x: dict, results: list[dict]):
        return EXCHANGE_NAMES[results.index(x)]

    results = [API.get_course(*token) for API in API_LISTS]  # Get prices for the token on exchanges
    prices = [(get_exchange_name(x, results), x, token) for x in results]
    # list: [..(exchange_name: str, price: float | None, symbol: str)]
    # Iterate through combinations
    for c in itertools.combinations(prices, 2):
        if None in [
            c[0][1]["price"],
            c[1][1]["price"],
        ]:  # If None in prices, we can't calculate the profit because at least one exchange doesn't sell it
            continue
        c = list(
            sorted(c, key=lambda x: x[1]["price"])
        )  # This guarantees that price_1 <= price_2 in the pair
        if (
            profit := (c[1][1]["price"] * 100 / c[0][1]["price"])
        ) >= MIN_GREEN_ALERT:  # * 100 for fixing non-integer division issues
            ask_bid_diff = (c[1][1]["ask"] - c[0][1]["bid"]) / c[0][1]["bid"] * 100
            price_buy = c[0][1]["price"]
            bid_buy = c[0][1]["bid"]
            ask_buy = c[0][1]["ask"]
            price_sell = c[1][1]["price"]
            bid_sell = c[1][1]["bid"]
            ask_sell = c[1][1]["ask"]
            # Colors for % in the message: green 3-5%, yellow 5.01-9%, red 9.01 and above %
            emojis = (
                "🟩🟩🟩"
                if (MIN_GREEN_ALERT <= profit < MIN_YELLOW_ALERT)
                else (
                    "🟨🟨🟨"
                    if (MIN_YELLOW_ALERT <= profit < MIN_RED_ALERT)
                    else "🟥🟥🟥"
                )
            )
            pre_msg = (
                f"\n{emojis}🔔 ══╣<b>{'-'.join(c[0][2])}</b>╠════╣<strong>{profit - 100:.2f}%</strong>╠══🔔{emojis}\n"
                f"════════════<b>PRICE/BID/ASK</b>════════════\n"
                f"  \n"
                f"BUY: <b><i>{c[0][0]}</i></b> | {price_buy:.8f}$ / <b><i>{bid_buy:.10f}$</i></b> / {ask_buy:.4f}$\n"
                f"  \n"
                f"SELL: <b><i>{c[1][0]}</i></b> | {price_sell:.8f}$ / {bid_sell:.4f}$ / <b><i>{ask_sell:.10f}$</i></b>\n"
                f"_______________________________\n"
                f"% ASK(SELL) / BID(BUY): <strong>[{ask_bid_diff:.2f}%]</strong>\n"
                f"══════════════════════════════\n"
                f"<i>Информация получена из API и обработана в: {datetime.now().strftime('%H:%M:%S')}</i>\n"
                f"══════════════════════════════\n"
            )

            pre_msg_log = (
                f"\n🔔 ══╣<b>{'-'.join(c[0][2])}</b>╠════╣<strong>{profit - 100:.2f}%</strong>╠══🔔 {emojis}\n"
                f"════════════<b>PRICE/BID/ASK</b>════════════\n"
                f"BUY: <b>{c[0][0]}</b> | {price_buy:.10f}$ / <b>{bid_buy:.1f}$</b> / {ask_buy:.1f}$\n"
                f"SELL: <b>{c[1][0]}</b> | {price_sell:.10f}$ / {bid_sell:.1f}$ / <b>{ask_sell:.1f}$</b>\n"
                f"% ASK(SELL) / BID(BUY): <strong>[{ask_bid_diff:.2f}%]</strong>\n"
                f"Информация получена из API и обработана в: {datetime.now().strftime('%H:%M:%S')}\n"
                f"══════════════════════════════\n"
            )

            MESSAGE += (
                pre_msg_log
                + f"Информация отправилась в буфер:{datetime.now().strftime('%H:%M:%S')}\n"
            )
            send_tg_message(
                CHAT,
                TOKEN,
                pre_msg
            )

    print(f"Token: {token}")
    # Return the message
    return MESSAGE


def get_mail_message() -> str:
    """
    For each token, we get its prices on the exchanges and calculate the profit for each price pair
    """
    MESSAGE = ""  # List to store the results
    threads = []
    results = []
    count = 0
    countF = 0


    for token in tokens:
        # Create and start a thread for each token
        thread = threading.Thread(
            target=lambda t: results.append(process_token(t)), args=(token,)
        )
        # print("Sleep 1 for 0.05 seconds create and start a thread for each token")
        time.sleep(0.05)
        thread.start()
        # print("Create and start a thread for each token")
        threads.append(thread)
        # print("Sleep 2 for 0.05 seconds create and start a thread for each token")
        time.sleep(0.05)  # Sleep for 0.01 seconds before starting the next thread

    # Wait for all threads to finish
    for thread in threads:
        thread.join()
        countF = (countF + 1)
        print("Wait for all threads to finish")

    # Collect messages from the results of sub-functions
    for result in results:
        MESSAGE += result
        count = (count + 1)
        # print("Collect messages from the results of sub-functions")
    res = (78 - count)
    return MESSAGE + f"\n<b>Информация выведена из буфера: </b>{datetime.now().strftime('%H:%M:%S')}\n<i>Создано процессов: <b>{count}</b></i>\n<i>Завершено процессов: <b>{countF}</b></i>\n<i>Ошибок вызвано в обработке - <b>{res}</b></i>\n"


def send_tg_message(chat: int, token: str, msg: str) -> None:
    """
    send_tg_message
    """
    r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json={"chat_id": chat, "text": msg, "parse_mode": "html"})
    return r

    # def send_tg_message(chat: int, token: str, msg: str) -> None:
    # r = requests.post(
    #     f"https://api.telegram.org/bot{token}/sendMessage",
    #     json={"chat_id": chat, "text": msg, "parse_mode": "html"},
    # )
    # print(r.text)


# send_tg_message(-1001941168480, "6196400766:neverGonnaGiveYouUp", "Ку лох")
