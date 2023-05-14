import asyncio
import logging
import config
import threading
import time
from bot_helper import get_pair, get_mail_message, send_tg_message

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
CHAT = TG["chat"]

# All handlers should be attached to the Router (or Dispatcher)
dispatcher = Dispatcher()

@dispatcher.update.outer_middleware()
async def database_transaction_middleware(
    handler: Callable[[Update, dict[str, Any]], Awaitable[Any]],
    event: Update,
    data: dict[str, Any]
) -> Any:
    if data["event_chat"].id in MASTERS or True:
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
    /get ETH BTC - вернет курс BTC к ETH
    /get BTC - вернет курс BTC к USDT (по умолчанию)</i>
    
<b>© NAC Team, 2023-{year}</b>
    """)
# , reply_markup=keyboard)

@dispatcher.message(Command(commands=["is_alive"]))
async def command_is_alive_handler(message: Message) -> None:
    await message.answer("🟢 В работе")

@dispatcher.message(Command(commands=["Bell"]))
async def command_is_alive_handler(message: Message) -> None:
    await message.answer("Fack you Jasper")

@dispatcher.message(Command(commands=["get_chat_id"]))
async def command_is_alive_handler(message: Message) -> None:
    await message.answer(str(message.chat.id))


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


# функция, которая будет выполняться в фоновом режиме
def start_background_task():
    print("I'm starting to parse the exchanges, get ready!")
    while True:
        msg = get_mail_message()
        print("Received data, processing.....")
        # got data  
        if msg: 
            send_tg_message(CHAT, TOKEN, msg)
            # bot.send_message(CHAT, msg)
        else:
            print("The received data is empty, no matches were found, I start processing again.....") 
            # got data is empty
            # time.sleep(10)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    # запуск функции в отдельном потоке
    threading.Thread(target=start_background_task).start()
    asyncio.run(main())







# insert your Telegram Bot API token here
# bot = Bot("TOKEN")





