"""Starter for Windows (DO NOT USE ON LINUX, SYSTEMD WILL HANDLE THAT)"""

import os
import sys

from bot_helper import send_tg_message
from config import Config

# Constants

CONFIG = Config()
TG = CONFIG.get("telegram")
MASTERS = TG["masters"]
TOKEN = TG["token"]
LOG_CHAT = TG["log_chat"]
CHAT = TG["chat"]

while True:
    try:
        python = sys.executable
        os.system(f"{python} bot.py")
        print("Bot restarted")
    except Exception as e: # pylint: disable=broad-exception-caught
        print(f"An error occurred: {e}")
        send_tg_message(LOG_CHAT, TOKEN, f"🟥🟥🟥\nAn error occurred: {e}")
