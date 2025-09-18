# --- main.py ---
import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

load_dotenv()

logging.basicConfig(
    level=os.getenv('LOG_LEVEL', 'INFO'),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

logger = logging.getLogger(__name__)

async def back_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик кнопки Назад"""
    await update.message.reply_text("Возврат в предыдущее меню")

async def home_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик кнопки Главное меню"""
    # Импортируем здесь чтобы избежать циклических импортов
    from modules.users import UserManager
    from modules.keyboards import main_keyboard
    
    user = update.effective_user
    user_manager = UserManager('users.db')
    access = user_manager.get_user_access(user.id)
    
    if access == 0:
        await update.message.reply_text("❌ У вас нет доступа к боту.")
        return
    
    await update.message.reply_text(
        "🚗 Добро пожаловать в систему учёта шин!\nВыберите действие:",
        reply_markup=main_keyboard()
    )

def main():
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN не установлен")
    
    application = ApplicationBuilder().token(token).build()
    
    # Регистрируем обработчики
    from handlers.base_handlers import register as register_base
    from handlers.search_handlers import register as register_search
    from handlers.add_handlers import register as register_add
    from handlers.edit_handlers import register as register_edit
    from handlers.delete_handlers import register as register_delete
    
    register_base(application)
    register_search(application)
    register_add(application)
    register_edit(application)
    register_delete(application)
    
    # Обработчики кнопок навигации
    application.add_handler(MessageHandler(filters.Regex("^◀️ Назад$"), back_handler))
    application.add_handler(MessageHandler(filters.Regex("^🏠 Главное меню$"), home_handler))
    
    logger.info("Бот запущен...")
    application.run_polling()

if __name__ == "__main__":
    main()