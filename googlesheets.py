# googlesheets.py — исправленная версия с Drive scope

import gspread
from google.oauth2.service_account import Credentials
import logging

logger = logging.getLogger(__name__)

class GoogleSheetManager:
    def __init__(self, credentials_path: str, sheet_name: str):
        try:
            # Добавляем оба scope — это решает 90% ошибок 403
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
            
            creds = Credentials.from_service_account_file(credentials_path, scopes=scopes)
            client = gspread.authorize(creds)
            self.sheet = client.open(sheet_name).sheet1
            logger.info("✅ Google Sheets успешно подключена")
        except Exception as e:
            logger.error(f"❌ Ошибка Sheets: {e}")
            self.sheet = None

    def check_if_exists(self, item_id: str):
        if not self.sheet:
            return False
        try:
            records = self.sheet.get_all_records()
            for row in records:
                if str(row.get('id')) == str(item_id):
                    return True
            return False
        except:
            return False

    def add_item(self, item: dict):
        if not self.sheet:
            logger.error("Sheets не подключена")
            return
        try:
            self.sheet.append_row(list(item.values()))
        except Exception as e:
            logger.error(f"Ошибка добавления в Sheets: {e}")

    def get_last_n_items(self, n: int):
        if not self.sheet:
            return []
        try:
            records = self.sheet.get_all_records()
            return records[-n:]
        except:
            return []