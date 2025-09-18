# --- handlers/delete_handlers.py ---
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes


async def delete(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    args = context.args
    if not args:
        await update.message.reply_text("🗑 Использование: /delete <id>")
        return

    # Здесь логика удаления записи из БД
    await update.message.reply_text(f"Запись с id {args[0]} удалена.")


def register(application: Application) -> None:
    application.add_handler(CommandHandler("delete", delete))
