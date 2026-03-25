import os
from dotenv import load_dotenv

load_dotenv()

# Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

# Google Sheets
GOOGLE_SHEET_NAME = os.getenv("GOOGLE_SHEET_NAME", "BonusHuntBotData")
GOOGLE_CREDENTIALS_PATH = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials.json")

# Gemini API для /ideas
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Настройки парсинга
PARSE_INTERVAL_MINUTES = 30
ANTI_BAN_MIN_SLEEP = 3
ANTI_BAN_MAX_SLEEP = 15

# Проверка критических переменных
if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN не указан в .env!")
if ADMIN_ID == 0:
    raise ValueError("ADMIN_ID не указан или неверный в .env!")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY не указан в .env!")