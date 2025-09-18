# --- handlers/search_handlers.py ---
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes


async def search(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = " ".join(context.args)
    if not query:
        await update.message.reply_text("🔎 Использование: /search <запрос>")
        return

    # Здесь должна быть логика поиска по БД
    await update.message.reply_text(f"Результаты поиска по запросу: {query}")


def register(application: Application) -> None:
    application.add_handler(CommandHandler("search", search))
