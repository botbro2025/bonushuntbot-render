import asyncio
import datetime
import hashlib
import logging
import os
import threading
import time

import schedule
import telebot
from telebot.types import Message

import config
from basemodule import AbstractModule
from gemini import GeminiService
from googlesheets import GoogleSheetManager
from loggingconfig import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

bot = telebot.TeleBot(config.TELEGRAM_BOT_TOKEN)

sheet_manager = GoogleSheetManager(config.GOOGLE_CREDENTIALS_PATH, config.GOOGLE_SHEET_NAME)
gemini_service = GeminiService(config.GEMINI_API_KEY)

loaded_modules = {}
enabled_modules = {}
start_time = datetime.datetime.now()
PARSE_INTERVAL_MINUTES = 5

def load_modules():
    global loaded_modules
    loaded_modules.clear()
    
    for filename in os.listdir("."):
        if filename.endswith(".py") and filename not in ["bot.py", "config.py", "test.py", "test_import.py"]:
            try:
                module_name = filename[:-3]
                mod = __import__(module_name)
                for attr_name in dir(mod):
                    attr = getattr(mod, attr_name)
                    if isinstance(attr, type) and issubclass(attr, AbstractModule) and attr is not AbstractModule:
                        instance = attr()
                        loaded_modules[instance.name] = instance
                        enabled_modules[instance.name] = True
                        logger.info(f"Модуль загружен и включён: {instance.name}")
            except Exception as e:
                logger.error(f"Ошибка загрузки {filename}: {e}")

# ====================== КОМАНДЫ ======================
@bot.message_handler(commands=['start'])
def send_start(message: Message):
    bot.reply_to(message, "Бот запущен.\n\nКоманды:\n/status\n/modules\n/bonus\n/ideas\n/enable bonus_hunt\n/disable bonus_hunt")

@bot.message_handler(commands=['status'])
def send_status(message: Message):
    uptime = str(datetime.datetime.now() - start_time).split('.')[0]
    active = sum(enabled_modules.values())
    bot.reply_to(message, f"Бот онлайн\nUptime: {uptime}\nАктивных модулей: {active}")

@bot.message_handler(commands=['modules'])
def list_modules(message: Message):
    if not loaded_modules:
        bot.reply_to(message, "Модулей нет")
        return
    text = "Модули:\n"
    for name in loaded_modules:
        status = "ВКЛ" if enabled_modules.get(name, False) else "ВЫКЛ"
        text += f"- {name} : {status}\n"
    bot.reply_to(message, text)

@bot.message_handler(commands=['enable'])
def enable_module(message: Message):
    try:
        _, name = message.text.split(maxsplit=1)
        if name in loaded_modules:
            enabled_modules[name] = True
            bot.reply_to(message, f"Модуль {name} включён")
            logger.info(f"Модуль {name} включён")
        else:
            bot.reply_to(message, f"Модуль {name} не найден")
    except:
        bot.reply_to(message, "Пример: /enable bonus_hunt")

@bot.message_handler(commands=['disable'])
def disable_module(message: Message):
    try:
        _, name = message.text.split(maxsplit=1)
        if name in loaded_modules:
            enabled_modules[name] = False
            bot.reply_to(message, f"Модуль {name} выключен")
        else:
            bot.reply_to(message, f"Модуль {name} не найден")
    except:
        bot.reply_to(message, "Пример: /disable bonus_hunt")

@bot.message_handler(commands=['bonus'])
def send_bonus(message: Message):
    items = sheet_manager.get_last_n_items(10)
    if not items:
        bot.reply_to(message, "Пока ничего не найдено")
        return
    text = "Последние находки:\n\n"
    for item in reversed(items):
        text += f"- {item.get('title', '—')}\n  {item.get('url', '#')}\n\n"
    bot.reply_to(message, text)

@bot.message_handler(commands=['ideas'])
def send_ideas(message: Message):
    bot.reply_to(message, "Генерирую идеи...")
    ideas = gemini_service.generate_ideas()
    bot.send_message(message.chat.id, ideas or "Ошибка генерации идей")

# ====================== ПАРСИНГ ======================
async def parsing_job():
    logger.info("=== ПОИСК БОНУСОВ ЗАПУЩЕН ===")
    for name, module in loaded_modules.items():
        if not enabled_modules.get(name, False):
            continue
        try:
            items = await module.parse()
            for item in items:
                if not module.validate(item):
                    continue
                item_id = hashlib.sha256(item.get('url', '').encode()).hexdigest()
                if not sheet_manager.check_if_exists(item_id):
                    text = module.format_message(item)
                    bot.send_message(config.ADMIN_ID, text)
                    sheet_manager.add_item({
                        "id": item_id,
                        "module": name,
                        "title": item.get("title", "N/A"),
                        "url": item.get("url", "N/A"),
                        "date_added": datetime.datetime.now().isoformat(),
                    })
                    logger.info(f"Новая находка: {item.get('title')}")
                    await asyncio.sleep(2)
        except Exception as e:
            logger.error(f"Ошибка в модуле {name}: {e}")

def run_scheduler():
    schedule.every(PARSE_INTERVAL_MINUTES).minutes.do(lambda: asyncio.create_task(parsing_job()))
    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    logger.info("Запуск BonusHuntBot для заработка...")
    load_modules()
    threading.Thread(target=run_scheduler, daemon=True).start()
    bot.send_message(config.ADMIN_ID, "Бот запущен и готов искать деньги!")
    try:
        bot.infinity_polling(skip_pending=True)
    except Exception as e:
        logger.critical(f"Бот упал: {e}")