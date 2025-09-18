# --- modules/keyboards.py ---
from telegram import ReplyKeyboardMarkup

def main_keyboard():
    return ReplyKeyboardMarkup([
        ['📝 Добавить шину'],
        ['🔍 Найти шину', '📋 Все шины'],
        ['✏️ Редактировать', '🗑️ Удалить'],
        ['📊 Экспорт в Excel'],
        ['ℹ️ Помощь']
    ], resize_keyboard=True)

def back_home_keyboard():
    return ReplyKeyboardMarkup([['◀️ Назад'], ['🏠 Главное меню']], resize_keyboard=True)

def edit_fields_keyboard():
    return ReplyKeyboardMarkup([
        ['👤 ФИО', '📋 Паспорт'],
        ['🏭 Производитель', '📏 Радиус'],
        ['📏 Ширина', '📏 Профиль'],
        ['🌤️ Сезон', '📝 Описание'],
        ['◀️ Назад', '🏠 Главное меню']
    ], resize_keyboard=True)

def confirm_keyboard():
    return ReplyKeyboardMarkup([['✅ Да', '❌ Нет'], ['◀️ Назад', '🏠 Главное меню']], resize_keyboard=True)