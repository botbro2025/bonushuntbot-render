# gemini.py

import logging
import google.generativeai as genai

logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self, api_key: str):
        try:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')  # или 'gemini-1.5-pro'
            logger.info("Gemini сервис готов")
        except Exception as e:
            logger.error(f"Gemini ошибка: {e}")
            self.model = None

    def generate_ideas(self):
        if not self.model:
            return "Gemini не запустился — проверь ключ в .env"

        prompt = """
        Ты эксперт по заработку в Украине 2026: бонусы казино, крипто-эйрдропы, скидки в магазинах, быстрые деньги.
        Дай 7–10 свежих идей.
        Каждая идея: коротко + источник (сайт/приложение, без РФ).
        Формат: - Идея: описание (источник)
        """
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"Gemini генерация ошибка: {e}")
            return "Ошибка генерации идей."