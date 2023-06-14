"""File with bot helpers functions"""
import requests
from decimal import Decimal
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
            f'{"Binance": <15}'  + f"| {beautify(b.get_course(*symbol))} | ({price_diff_list[4]})%" + "\n"
            f'{"OKX": <15}' + f"| {beautify(o.get_course(*symbol))} | ({price_diff_list[5]})%" + "\n"
            f'{"ByBit": <15}' + f"| {beautify(by.get_course(*symbol))} | ({price_diff_list[6]})%" + "\n"
            f"<b>Последнее обновление: </b>{datetime.now().strftime('%H:%M:%S')}"
        )
        return res
    except Exception as e:
        # raise e
        res = f"\n🔴 Ошибка\n<b>Последнее обновление: </b>{datetime.now().strftime('%H:%M:%S')}"
        return res
    

def process_token(token):
    MESSAGE = "" # list to store the results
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

    
    # остальной код для обработки цен и создания сообщения
    
    def get_exchange_name(x: dict, results: list[dict]):
        return EXCHANGE_NAMES[results.index(x)]

    results = [API.get_course(*token) for API in API_LISTS]  # получение цен на биржах для токена
    prices = [(get_exchange_name(x, results), x, token) for x in results]

    """
    For each token we get its prices on the exchanges and calculate the profit for each prices pairs
    """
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
            emojis = "🟩🟩🟩🟩🟩🟩" if (MIN_GREEN_ALERT  <= profit < MIN_YELLOW_ALERT) else (
                     "🟨🟨🟨🟨🟨🟨" if (MIN_YELLOW_ALERT <= profit < MIN_RED_ALERT) else 
                     "🟥🟥🟥🟥🟥🟥"
            )
            pre_msg = (
                f"\n🔔 {'-'.join(c[0][2])} [{profit - 100:.2f}%]\n{emojis}\n"
                f"<b>PRICE / BID / ASK</b>\n"
                f"BUY: {c[0][0]} | {price_buy:.10f}$ / {bid_buy:.10f}$ / {ask_buy:.10f}$\n"
                f"SELL: {c[1][0]} | {price_sell:.10f}$ / {bid_sell:.10f}$ / {ask_sell:.10f}$\n"
                f"% разница ASK (SELL) / BID (BUY) для пары цен: [{ask_bid_diff:.2f}%]\n"
                f"\n<b>Информация получена из API и обработана в: </b>{datetime.now().strftime('%H:%M:%S')}\n"
            )
            MESSAGE += (pre_msg + f"\n<b>Информация отправилась в буфер: </b>{datetime.now().strftime('%H:%M:%S')}\n\n")
            send_tg_message(-1001907850652, TOKEN, pre_msg + f"\n<b>Информация выведена в обход буфера в: </b>{datetime.now().strftime('%H:%M:%S')}\n\n")
            # MESSAGE += "-" * 5 + f"\n<b>🔔</b> {'-'.join(c[0][2])} [{profit - 100}%] \n\nPRICE / BID / ASK\nBUY: {c[0][0]} | {c[0][1]}$\nSELL: {c[1][0]} | {c[1][1]}$\n\n"
            # MESSAGE += "-" * 5 + f"\n<b>Symbol:</b> {' в сравнении с курсом '.join(c[0][2])}\n<b>Method:</b> {c[0][0]}({c[0][1]}$) -> {c[1][0]}({c[1][1]}$)\n<b>BID/ASK ({c[0][0]}):</b> {c[0][1]['bid']}/{c[0][1]['ask']}\n<b>BID/ASK ({c[1][0]}):</b> {c[1][1]['bid']}/{c[1][1]['ask']}\n<b>Profit:</b> {profit - 100}%\n\n"
    
    # возвращаем сообщение
    return MESSAGE


def get_mail_message() -> str:
    MESSAGE = "" # list to store the results
    threads = []
    results = []

    for token in tokens:
        # Для каждого токена создаем и запускаем подфункцию в отдельном потоке
        thread = threading.Thread(target=lambda t: results.append(process_token(t)), args=(token,))
        thread.start()
        threads.append(thread)

    # Дожидаемся окончания выполнения всех потоков
    for thread in threads:
        thread.join()

    # Собираем сообщения из результатов подфункций
    for result in results:
        MESSAGE += result

    return MESSAGE + f"\n<b>Информация выведена из буфера: </b>{datetime.now().strftime('%H:%M:%S')}\n\n"


def send_tg_message(chat: int, token: str, msg: str) -> None:
    r = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat, "text": msg, "parse_mode": "html"},
    )
    print(r.text)


# send_tg_message(-1001941168480, "6196400766:neverGonnaGiveYouUp", "Ку лох")
