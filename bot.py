import asyncio
import logging
import config
import threading
import time
from bot_helper import get_pair
from tokens import tokens
from itertools import combinations

from api import (
    KucoinAPI,
    HuobiGlobalAPI,
    MEXCAPI,
    GateIoAPI,
    BinanceAPI,
    OKXAPI,
    ByBitAPI,
)



from aiogram import Bot, Dispatcher, Router, types
from aiogram.filters import Command, CommandObject
from aiogram.types import Message, Update, KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardButton
from typing import Any, Awaitable, Callable
from datetime import datetime 

# Constants
CONFIG = config.Config()
TG = CONFIG.get("telegram")
MASTERS = TG["masters"]
TOKEN = TG["token"]

# All handlers should be attached to the Router (or Dispatcher)
dispatcher = Dispatcher()

@dispatcher.update.outer_middleware()
async def database_transaction_middleware(
    handler: Callable[[Update, dict[str, Any]], Awaitable[Any]],
    event: Update,
    data: dict[str, Any]
) -> Any:
    if data["event_chat"].id in MASTERS:
        return await handler(event, data)
    return False


    

@dispatcher.message(Command(commands=["start"]))
async def command_start_handler(message: Message) -> None:
        # async def cmd_start(message: types.Message):
        #  kb = [
        #     [types.KeyboardButton(text="start")],
        # ]
        # keyboard = types.ReplyKeyboardMarkup(keyboard=kb)
    """
    This handler receive messages with `/start` command
    """
    # print(message)
    year = datetime.now().year
    # Most event objects have aliases for API methods that can be called in events' context
    # For example if you want to answer to incoming message you can use `message.answer(...)` alias
    # and the target chat will be passed to :ref:`aiogram.methods.send_message.SendMessage`
    # method automatically or call API method directly via
    # Bot instance: `bot.send_message(chat_id=message.chat.id, ...)`
    # await message.answer(
    await message.answer(f"""Привет, <b>{message.from_user.full_name}</b>, я межбиржевый парсер-бот, в рабочем состоянии я вывожу информацию о тех биржах, на которых разница в цене токенов превышает 3%. По запросу токена я могу вывести актуальную информацию о нем и его цене. Также вы можете подписаться на рассылку курсов.
    
<b>➕ Команды:</b>
• <u>/start</u> - перезапустить бота
• <u>/is_alive</u> - бот ответит, если сейчас работает
• <u>/get A B?</u> - курс валюты A к B на поддерживаемых биржах.
    <i>Например:
    /get BTC ETH - вернет курс BTC к ETH
    /get BTC - вернет курс BTC к USDT (по умолчанию)</i>
    
<b>© NAC Team, 2023-{year}</b>
    """)
# , reply_markup=keyboard)

@dispatcher.message(Command(commands=["is_alive"]))
async def command_is_alive_handler(message: Message) -> None:
    await message.answer("🟢 В работе")


@dispatcher.message(Command(commands=["get"]))
async def command_is_alive_handler(message: Message,  command: CommandObject) -> None:
    if not command.args:
        return await message.answer("🔴 Укажите один или два токена в верхнем регистре через пробел. Пример использования - /start")
    symbol = command.args.split()
    if len(symbol) > 2:
        return await message.answer("🔴 Укажите один или два токена в верхнем регистре через пробел. Пример использования - /start")
    if len(symbol) == 1:
        symbol.append("USDT") # 1 валюта - добавляем USDT в пару
    # ЭТО НЕ ТЕ КНОПКИ!
    # kb = [
    #     [KeyboardButton(text="Обновить")]
    # ]
    # keyboard = ReplyKeyboardMarkup(keyboard=kb)
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(
        text="Обновить",
        callback_data=f"get {command.args}")
    )
    await message.reply(get_pair(symbol), reply_markup=builder.as_markup())
    
@dispatcher.callback_query(lambda c: c.data.startswith("get "))
async def send_random_value(callback: types.CallbackQuery):
    symbol = callback.data.split()[1:]
    if len(symbol) == 1:
        symbol.append("USDT")
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(
        text="Обновить",
        callback_data=callback.data)
    )
    await callback.answer(text="Подождите пару секунд...")
    await callback.message.edit_text(get_pair(symbol), reply_markup=builder.as_markup())



async def main() -> None:
    # Initialize Bot instance with a default parse mode which will be passed to all API calls
    bot = Bot(TOKEN, parse_mode="HTML")
    # And the run events dispatching
    await dispatcher.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())







# insert your Telegram Bot API token here
bot = Bot("TOKEN")

k = KucoinAPI()
h = HuobiGlobalAPI()
m = MEXCAPI()
g = GateIoAPI()
b = BinanceAPI()
o = OKXAPI()
by = ByBitAPI()

API_LISTS = [k, h, m, g, b, o, by]
EXCHANGE_NAMES = ["Kucoin", "HuobiGlobal", "MEXC", "GateIO", "Binance", "OKX", "ByBit"]


# функция, которая будет выполняться в фоновом режиме
def start_background_task():
    while True:
        for symbol in tokens:
            results = [API.get_course(*symbol) for API in API_LISTS]
            prices = [(get_exchange_name(x, results), x["price"], symbol) for x in results]

            # iterate through combinations
            for c in combinations(prices, 2):
                if None in [c[0][1], c[1][1]]:
                    # at least one price is not defined
                    continue
                c = list(sorted(c, key=lambda x: x[1]))
                if c[1][1] * 100 / c[0][1] >= 103:
                    # send message to Telegram
                    message = f"{c[0][0]}({c[0][1]}) -> {c[1][0]}({c[1][1]})\nSymbol: {c[0][2]}"
                    # Обязательно замените "your_telegram_bot_api_token_here"на свой фактический токен Telegram Bot API и "your_chat_id_here"идентификатор чата, в котором вы хотите получать уведомления.
                    bot.send_message(chat_id="your_chat_id_here", text=message)

        time.sleep(60)


# запуск функции в отдельном потоке
threading.Thread(target=start_background_task).start()
