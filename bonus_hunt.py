# bonus_hunt.py — модуль поиска бонусов (исправленная и улучшенная версия)

import asyncio
import random
import httpx
from bs4 import BeautifulSoup
from fake_useragent import UserAgent

from basemodule import AbstractModule


class BonusHuntModule(AbstractModule):
    def __init__(self):
        super().__init__("bonus_hunt")
        self.ua = UserAgent()
        self.headers = {"User-Agent": self.ua.random}

    async def parse(self):
        items = []
        # Сайты для парсинга (можно добавлять новые)
        sources = [
            "https://pin-up.ua/bonuses/",
            "https://vulkanvegas.com/ru/promotions",
            "https://1win.pro/bonuses",
        ]

        async with httpx.AsyncClient(headers=self.headers, timeout=15, follow_redirects=True) as client:
            for url in sources:
                try:
                    response = await client.get(url)
                    
                    if response.status_code != 200:
                        print(f"[{self.name}] Статус {response.status_code} на {url}")
                        continue

                    soup = BeautifulSoup(response.text, 'html.parser')

                    # Ищем карточки бонусов (универсальный поиск)
                    bonus_cards = soup.find_all(['div', 'article', 'section'], 
                                              class_=lambda x: x and any(word in x.lower() for word in ['bonus', 'promo', 'offer', 'card']))

                    for card in bonus_cards[:6]:   # максимум 6 с одного сайта
                        # Заголовок
                        title_tag = card.find(['h2', 'h3', 'h4', 'span', 'strong'], 
                                            class_=lambda x: x and any(word in str(x).lower() for word in ['title', 'name', 'bonus']))
                        title = title_tag.get_text(strip=True) if title_tag else "Бонус без названия"

                        # Ссылка
                        link_tag = card.find('a', href=True)
                        link = link_tag['href'] if link_tag else url

                        # Приводим ссылку к полному виду
                        if not link.startswith("http"):
                            base = url.rstrip('/')
                            link = base + '/' + link.lstrip('/') if link.startswith('/') else base

                        items.append({
                            "title": title,
                            "url": link,
                            "profit": "До 5000 грн",      # потом сделаем умный расчёт
                            "source": self.name
                        })

                    print(f"[{self.name}] Найдено {len(bonus_cards)} карточек на {url}")

                except Exception as e:
                    print(f"[{self.name}] Ошибка при парсинге {url}: {e}")

                await asyncio.sleep(random.uniform(4, 9))  # анти-бан

        return items

    def validate(self, item):
        """Фильтруем мусор"""
        bad_words = ["закончился", "неактивен", "expired", "старый", "архив", "закрыт"]
        title_lower = item["title"].lower()
        return not any(word in title_lower for word in bad_words)

    def format_message(self, item):
        """Красивое сообщение для Telegram"""
        return (
            f"🎰 **Новый бонус найден!**\n\n"
            f"**{item['title']}**\n"
            f"💰 Потенциал: {item.get('profit', '—')}\n"
            f"🔗 [Забрать бонус]({item['url']})\n"
            f"📍 Источник: Bonus Hunt"
        )