# --- handlers/add_handlers.py ---
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, ConversationHandler, MessageHandler, filters, ContextTypes
from modules.tires import TireManager
from modules.keyboards import back_home_keyboard
import logging
import re

logger = logging.getLogger(__name__)

# Состояния диалога
(
    INPUT_CLIENT_FIO, INPUT_CLIENT_PASSPORT, INPUT_MANUFACTURER,
    INPUT_RADIUS, INPUT_WIDTH, INPUT_PROFILE, INPUT_STAGGERED_YN,
    INPUT_SEASON, INPUT_DESCRIPTION
) = range(9)

# Списки для выбора
PRODUCERS = [
    "Michelin", "Bridgestone", "Continental", "Goodyear", "Pirelli",
    "Yokohama", "Nokian", "Hankook", "Toyo", "Falken",
    "Maxxis", "Laufenn", "Sailun", "Triangle", "Goodride",
]
RADIUSES = ["R14", "R15", "R16", "R16c", "R17", "R18", "R19", "R20", "R21", "R22", "R23"]
WIDTHS = [str(x) for x in range(155, 315, 5)]
PROFILES = [str(x) for x in range(30, 91, 5)]

def validate_nonempty(text: str, min_len: int = 2, max_len: int = 128) -> bool:
    return text and min_len <= len(text.strip()) <= max_len

def validate_passport(text: str) -> bool:
    return bool(text and re.fullmatch(r"[0-9\-\s]{6,20}", text.strip()))

async def add_tire_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начало добавления шины"""
    from modules.users import UserManager
    user_manager = UserManager('users.db')
    access = user_manager.get_user_access(update.effective_user.id)
    
    if access < 2:
        await update.message.reply_text("❌ У вас нет прав для добавления записей.")
        return ConversationHandler.END
    
    tire_manager = TireManager('tires.db', 'tires_completed.db')
    contract_number = tire_manager.get_next_contract_number()
    context.user_data['contract_number'] = contract_number
    
    await update.message.reply_text(
        f"📄 Номер договора: {contract_number}\n\nВведите ФИО клиента:",
        reply_markup=back_home_keyboard()
    )
    return INPUT_CLIENT_FIO

async def input_client_fio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if text in ('◀️ Назад', '🏠 Главное меню'):
        await update.message.reply_text("Действие отменено.")
        return ConversationHandler.END
    
    if not validate_nonempty(text, 3, 100):
        await update.message.reply_text("Введите корректное ФИО (3–100 символов)")
        return INPUT_CLIENT_FIO
    
    context.user_data['client_fio'] = text
    await update.message.reply_text("Введите паспортные данные:")
    return INPUT_CLIENT_PASSPORT

async def input_client_passport(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if text in ('◀️ Назад', '🏠 Главное меню'):
        await update.message.reply_text("Действие отменено.")
        return ConversationHandler.END
    
    if not validate_passport(text):
        await update.message.reply_text("Введите паспорт (только цифры/пробел/дефис, 6–20 симв.)")
        return INPUT_CLIENT_PASSPORT
    
    context.user_data['client_passport'] = text
    
    keyboard = [PRODUCERS[i:i+3] for i in range(0, len(PRODUCERS), 3)]
    keyboard.append(['Другое', '◀️ Назад', '🏠 Главное меню'])
    
    await update.message.reply_text(
        "Выберите производителя:",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    return INPUT_MANUFACTURER

async def input_manufacturer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if text == '◀️ Назад':
        await update.message.reply_text("Введите паспортные данные:", reply_markup=back_home_keyboard())
        return INPUT_CLIENT_PASSPORT
    if text == '🏠 Главное меню':
        await update.message.reply_text("Действие отменено.")
        return ConversationHandler.END
    
    if text == 'Другое':
        await update.message.reply_text("Введите производителя вручную:", reply_markup=back_home_keyboard())
        return INPUT_MANUFACTURER
    
    if text not in PRODUCERS:
        await update.message.reply_text("Пожалуйста, выберите производителя из списка.")
        return INPUT_MANUFACTURER
    
    context.user_data['manufacturer'] = text
    
    keyboard = [RADIUSES[i:i+3] for i in range(0, len(RADIUSES), 3)]
    keyboard.append(['Другое', '◀️ Назад', '🏠 Главное меню'])
    
    await update.message.reply_text(
        "Выберите радиус:",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    return INPUT_RADIUS

async def input_radius(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if text == '◀️ Назад':
        keyboard = [PRODUCERS[i:i+3] for i in range(0, len(PRODUCERS), 3)]
        keyboard.append(['◀️ Назад', '🏠 Главное меню'])
        await update.message.reply_text("Выберите производителя:", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
        return INPUT_MANUFACTURER
    if text == '🏠 Главное меню':
        await update.message.reply_text("Действие отменено.")
        return ConversationHandler.END
    
    if text == 'Другое':
        await update.message.reply_text("Введите радиус вручную (например, R17):", reply_markup=back_home_keyboard())
        return INPUT_RADIUS
    
    if text not in RADIUSES:
        await update.message.reply_text("Пожалуйста, выберите радиус из списка.")
        return INPUT_RADIUS
    
    context.user_data['radius'] = text
    
    keyboard = [WIDTHS[i:i+5] for i in range(0, len(WIDTHS), 5)]
    keyboard.append(['Другое', '◀️ Назад', '🏠 Главное меню'])
    
    await update.message.reply_text(
        "Выберите ширину:",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    return INPUT_WIDTH

async def input_width(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if text == '◀️ Назад':
        keyboard = [RADIUSES[i:i+3] for i in range(0, len(RADIUSES), 3)]
        keyboard.append(['◀️ Назад', '🏠 Главное меню'])
        await update.message.reply_text("Выберите радиус:", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
        return INPUT_RADIUS
    if text == '🏠 Главное меню':
        await update.message.reply_text("Действие отменено.")
        return ConversationHandler.END
    
    if text == 'Другое':
        await update.message.reply_text("Введите ширину вручную (например, 205):", reply_markup=back_home_keyboard())
        return INPUT_WIDTH
    
    if text not in WIDTHS:
        await update.message.reply_text("Пожалуйста, выберите ширину из списка.")
        return INPUT_WIDTH
    
    context.user_data['width'] = text
    
    keyboard = [PROFILES[i:i+5] for i in range(0, len(PROFILES), 5)]
    keyboard.append(['Другое', '◀️ Назад', '🏠 Главное меню'])
    
    await update.message.reply_text(
        "Выберите профиль:",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    return INPUT_PROFILE

async def input_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if text == '◀️ Назад':
        keyboard = [WIDTHS[i:i+5] for i in range(0, len(WIDTHS), 5)]
        keyboard.append(['◀️ Назад', '🏠 Главное меню'])
        await update.message.reply_text("Выберите ширину:", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
        return INPUT_WIDTH
    if text == '🏠 Главное меню':
        await update.message.reply_text("Действие отменено.")
        return ConversationHandler.END
    
    if text == 'Другое':
        await update.message.reply_text("Введите профиль вручную (например, 55):", reply_markup=back_home_keyboard())
        return INPUT_PROFILE
    
    if text not in PROFILES:
        await update.message.reply_text("Пожалуйста, выберите профиль из списка.")
        return INPUT_PROFILE
    
    context.user_data['profile'] = text
    
    await update.message.reply_text(
        "Комплект разноширокий?",
        reply_markup=ReplyKeyboardMarkup([["Да", "Нет"], ["◀️ Назад", "🏠 Главное меню"]], resize_keyboard=True)
    )
    return INPUT_STAGGERED_YN

async def input_staggered_yn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if text == '◀️ Назад':
        keyboard = [PROFILES[i:i+5] for i in range(0, len(PROFILES), 5)]
        keyboard.append(['◀️ Назад', '🏠 Главное меню'])
        await update.message.reply_text("Выберите профиль:", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
        return INPUT_PROFILE
    if text == '🏠 Главное меню':
        await update.message.reply_text("Действие отменено.")
        return ConversationHandler.END
    
    if text not in ('Да', 'Нет'):
        await update.message.reply_text("Выберите 'Да' или 'Нет'.")
        return INPUT_STAGGERED_YN
    
    context.user_data['is_staggered'] = (text == 'Да')
    
    await update.message.reply_text(
        "Выберите сезон:",
        reply_markup=ReplyKeyboardMarkup([["Лето", "Зима", "Всесезонка"], ["◀️ Назад", "🏠 Главное меню"]], resize_keyboard=True)
    )
    return INPUT_SEASON

async def input_season(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if text == '◀️ Назад':
        await update.message.reply_text("Комплект разноширокий?", reply_markup=ReplyKeyboardMarkup([["Да", "Нет"], ["◀️ Назад", "🏠 Главное меню"]], resize_keyboard=True))
        return INPUT_STAGGERED_YN
    if text == '🏠 Главное меню':
        await update.message.reply_text("Действие отменено.")
        return ConversationHandler.END
    
    if text not in ("Лето", "Зима", "Всесезонка"):
        await update.message.reply_text("Выберите сезон из списка.")
        return INPUT_SEASON
    
    context.user_data['season'] = text
    await update.message.reply_text("Введите описание/примечание:", reply_markup=back_home_keyboard())
    return INPUT_DESCRIPTION

async def input_description(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if text in ('◀️ Назад', '🏠 Главное меню'):
        await update.message.reply_text("Действие отменено.")
        return ConversationHandler.END
    
    context.user_data['description'] = text
    
    tire_manager = TireManager('tires.db', 'tires_completed.db')
    success = tire_manager.add_tire({
        'contract_number': context.user_data['contract_number'],
        'client_fio': context.user_data['client_fio'],
        'client_passport': context.user_data['client_passport'],
        'manufacturer': context.user_data['manufacturer'],
        'radius': context.user_data['radius'],
        'width': context.user_data['width'],
        'profile': context.user_data['profile'],
        'is_staggered': context.user_data.get('is_staggered', False),
        'season': context.user_data['season'],
        'description': context.user_data['description']
    })
    
    if success:
        await update.message.reply_text("✅ Запись добавлена!")
    else:
        await update.message.reply_text("❌ Ошибка при добавлении записи.")
    
    context.user_data.clear()
    return ConversationHandler.END

async def cancel_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Действие отменено.")
    context.user_data.clear()
    return ConversationHandler.END

def register(application: Application) -> None:
    conv_handler = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^📝 Добавить шину$"), add_tire_start)],
        states={
            INPUT_CLIENT_FIO: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_client_fio)],
            INPUT_CLIENT_PASSPORT: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_client_passport)],
            INPUT_MANUFACTURER: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_manufacturer)],
            INPUT_RADIUS: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_radius)],
            INPUT_WIDTH: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_width)],
            INPUT_PROFILE: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_profile)],
            INPUT_STAGGERED_YN: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_staggered_yn)],
            INPUT_SEASON: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_season)],
            INPUT_DESCRIPTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_description)],
        },
        fallbacks=[MessageHandler(filters.Regex("^(◀️ Назад|🏠 Главное меню)$"), cancel_handler)],
        allow_reentry=True,
    )
    application.add_handler(conv_handler)