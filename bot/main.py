#!/usr/bin/env python3
"""
Главный файл Telegram-бота.
Запуск: python main.py
"""
import logging
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)

from handlers.start import start
from handlers.horoscope import horo_entry, horo_button
from handlers.game import game_entry, game_button
from config import BOT_TOKEN  # если токен храните в config.py

# Уровень логов – INFO
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
log = logging.getLogger(__name__)


def run() -> None:
    """Создаём и запускаем приложение."""
    app = Application.builder().token(BOT_TOKEN).build()

    # Команда /start
    app.add_handler(CommandHandler("start", start))

    # Текстовые кнопки из главного меню
    app.add_handler(MessageHandler(filters.Regex("^♈ Гороскоп$"), horo_entry))
    app.add_handler(MessageHandler(filters.Regex("^🎲 Игра$"), game_entry))

    # Inline-Callback'и
    app.add_handler(CallbackQueryHandler(horo_button, pattern="^horo_"))
    app.add_handler(CallbackQueryHandler(game_button, pattern="^guess_"))
    app.add_handler(CallbackQueryHandler(start, pattern="^main_menu$"))

    # Стартуем long-polling
    log.info("Бот запущен.")
    app.run_polling()


if __name__ == "__main__":
    run()