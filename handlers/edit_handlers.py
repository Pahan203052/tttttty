# --- handlers/edit_handlers.py ---
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes


async def edit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    args = context.args
    if not args:
        await update.message.reply_text("✏ Использование: /edit <id> <новые данные>")
        return

    # Здесь логика редактирования записи в БД
    await update.message.reply_text(f"Запись с id {args[0]} изменена.")


def register(application: Application) -> None:
    application.add_handler(CommandHandler("edit", edit))
