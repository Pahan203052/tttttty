# --- handlers/base_handlers.py ---
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)


# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("👋 Привет! Я бот для работы с шинами.")


# Команда /help
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "📖 Доступные команды:\n"
        "/start - начать работу\n"
        "/help - помощь\n"
        "/add - добавить запись\n"
        "/search - поиск\n"
        "/edit - редактировать\n"
        "/delete - удалить"
    )


def register(application: Application) -> None:
    """Регистрация базовых команд"""
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
