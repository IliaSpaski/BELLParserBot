"""Main file for the bot"""
import asyncio
import logging
import threading
import os
import signal
import time
from datetime import datetime
from typing import Any, Awaitable, Callable
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, CommandObject
from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardButton
from bot_helper import get_pair, get_mail_message, send_tg_message
import config

# Constants
CONFIG = config.Config()
TG = CONFIG.get("telegram")
MASTERS = TG["masters"]
TOKEN = TG["token"]
LOG_CHAT = TG["log_chat"]
CHAT = TG["chat"]


# All handlers should be attached to the Router (or Dispatcher)
dispatcher = Dispatcher()

@dispatcher.update.outer_middleware()
async def database_transaction_middleware( # pylint: disable=missing-function-docstring
    handler: Callable[[types.Update, dict[str, Any]], Awaitable[Any]],
    event: types.Update,
    data: dict[str, Any]
) -> Any:
    if data["event_chat"].id in MASTERS:
        return await handler(event, data)
    return False

@dispatcher.message(Command(commands=["start"]))
async def command_start_handler(message: types.Message) -> None:
    """Command start"""
    year = datetime.now().year
    await message.answer (f"""
<b>➕ Команды:</b>
• <u>/help</u> - Вывести информацию о боте.
• <u>/is_alive</u> - бот ответит, если сейчас работает.
• <u>/restart</u> - ресетнуть с ноги бота если он завтыкал.
• <u>/get</u> A B? - курс валюты A к B на поддерживаемых биржах.
    <i>Например:
        </i><u>/get</u> ETH BTC <i>- вернет курс BTC к ETH
        </i><u>/get</u> BTC <i>- вернет курс BTC к USDT (по умолчанию)</i>
    
<b>© NAC Team, 2023-{year}</b>
    """)

@dispatcher.message(Command(commands=["help"]))
async def command_help_handler(message: types.Message) -> None:
    """Command help"""
    year = datetime.now().year
    # Most event objects have aliases for API methods that can be called in events' context
    # For example if you want to answer to incoming message you can use `message.answer(...)` alias
    # and the target chat will be passed to :ref:`aiogram.methods.send_message.SendMessage`
    # method automatically or call API method directly via
    # Bot instance: `bot.send_message(chat_id=message.chat.id, ...)`
    # await message.answer(
    await message.answer(f"""Привет, <b>{message.from_user.full_name}</b>, я межбиржевый парсер-бот,
      в рабочем состоянии я вывожу информацию о тех биржах, на которых разница в цене токенов превышает 3%.
        По запросу токена я могу вывести актуальную информацию о нем и его цене.
        Также вы можете подписаться на рассылку курсов.

<b>➕ Команды:</b>
• <u>/help</u> - Вывести информацию о боте.
• <u>/is_alive</u> - бот ответит, если сейчас работает.
• <u>/restart</u> - ресетнуть с ноги бота если он завтыкал.
• <u>/get</u> A B? - курс валюты A к B на поддерживаемых биржах.
    <i>Например:
        </i><u>/get</u> ETH BTC <i>- вернет курс BTC к ETH
        </i><u>/get</u> BTC <i>- вернет курс BTC к USDT (по умолчанию)</i>
    
<b>© NAC Team, 2023-{year}</b>
    """)

@dispatcher.message(Command(commands=["is_alive"]))
async def command_is_alive_handler(message: types.Message) -> None:
    """Command is_alive"""
    await message.answer("🟢 В работе")

@dispatcher.message(Command(commands=["restart"]))
async def command_off_handler(message: types.Message) -> None:
    """Command restart"""
    await message.answer("Restarting...")
    await message.answer("/is_alive")
    os.kill(os.getpid(), signal.SIGTERM)

@dispatcher.message(Command(commands=["get_chat_id"]))
async def command_get_chat_id_handler(message: types.Message) -> None:
    """Command get_chat_id"""
    await message.answer(str(message.chat.id))

@dispatcher.message(Command(commands=["get"]))
async def command_get_handler(message: types.Message, command: CommandObject) -> None:
    """Command get"""
    if not command.args:
        return await message.answer((
            "🔴 Укажите один или два токена в верхнем регистре через пробел. "
            "Пример использования - /start"
        ))
    symbol = command.args.split()
    if len(symbol) > 2:
        return await message.answer((
            "🔴 Укажите один или два токена в верхнем регистре через пробел. "
            "Пример использования - /start"
        ))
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
async def get_currency(callback: types.CallbackQuery):
    """Function to get & send currency pair"""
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


async def main() -> None: # pylint: disable=missing-function-docstring
    # Initialize Bot instance with a default parse mode which will be passed to all API calls
    bot = Bot(TOKEN, parse_mode="HTML")
    # And the run events dispatching
    await dispatcher.start_polling(bot)


# функция, которая будет выполняться в фоновом режиме
def start_background_task():
    """Function to start background parsing"""
    count = 1;
    error = 0   
    # print("I'm starting to parse the exchanges, get ready!")
    while True:
        msg = get_mail_message()
        # print("Received data, processing.....")
        # got data
        if msg:
            send_tg_message(LOG_CHAT, TOKEN, msg + f"<i>Без перезагрузки выведенo: <b>{count}</b> итераций</i>\n")
            print("time.sleep(30)")
            time.sleep(10)
            count = (count + 1)
            print(f"!!!!!!!!!!!Count: {count}!!!!!!!!!!!")
            print(f"!!!!!!!!!!!ERROR: {error}!!!!!!!!!!!")
            # bot.send_message(CHAT, msg)
        else:
            time.sleep(1)
            count = 0
            error = (error + 1)
            # print("The received data is empty, no matches were found, I start processing again..")
            # got data is empty



# if __name__ == "__starter__" or True:
    # logging.basicConfig(level=logging.INFO)
    # # запуск функции в отдельном потоке
    # threading.Thread(target=start_background_task).start()
    # # print("Bot scratch")
    # asyncio.run(main())
logging.basicConfig(level=logging.INFO)
# запуск функции в отдельном потоке
threading.Thread(target=start_background_task).start()
# print("Bot scratch")
asyncio.run(main())