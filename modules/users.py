import sqlite3
import logging
import os
from datetime import datetime
from typing import Optional

logger = logging.getLogger(name)

class UserManager:
def init(self, db_path: str):
self.db_path = db_path
self.init_users_db()
def init_users_db(self):
    """Инициализация базы пользователей"""
    with sqlite3.connect(self.db_path) as conn:
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT,
                access_level INTEGER DEFAULT 0,
                requested_at TEXT
            )
        ''')
        c.execute('CREATE INDEX IF NOT EXISTS idx_users_access ON users(access_level)')
        conn.commit()

def register_user(self, user_id: int, username: str) -> int:
    """Регистрация нового пользователя"""
    with sqlite3.connect(self.db_path) as conn:
        c = conn.cursor()
        c.execute("SELECT access_level FROM users WHERE id = ?", (user_id,))
        row = c.fetchone()
        
        if row:
            return row[0]
        
        admin_id = int(os.getenv('ADMIN_ID', '575241725'))
        access = 3 if user_id == admin_id else 0
        requested_at = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        
        c.execute(
            "INSERT INTO users (id, username, access_level, requested_at) VALUES (?, ?, ?, ?)",
            (user_id, username, access, requested_at),
        )
        conn.commit()
        return access

def get_user_access(self, user_id: int) -> int:
    """Получить уровень доступа пользователя"""
    with sqlite3.connect(self.db_path) as conn:
        c = conn.cursor()
        c.execute("SELECT access_level FROM users WHERE id = ?", (user_id,))
        row = c.fetchone()
        return row[0] if row else 0

def set_user_role(self, user_id: int, role: int) -> bool:
    """Установить роль пользователя"""
    with sqlite3.connect(self.db_path) as conn:
        c = conn.cursor()
        c.execute("SELECT id FROM users WHERE id = ?", (user_id,))
        
        if c.fetchone():
            c.execute("UPDATE users SET access_level = ? WHERE id = ?", (role, user_id))
        else:
            requested_at = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            c.execute(
                "INSERT INTO users (id, username, access_level, requested_at) VALUES (?, ?, ?, ?)",
                (user_id, None, role, requested_at),
            )
        conn.commit()
        return True
    async def cancel_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик отмены действий"""
    from handlers.base_handlers import start_command
    await start_command(update, context)
    return ConversationHandler.END