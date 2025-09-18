# --- modules/tires.py ---
import sqlite3
import logging
import pandas as pd
import openpyxl
from datetime import datetime
import pytz
from typing import List, Tuple, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

class TireManager:
    def __init__(self, db_path: str, completed_db_path: str):
        self.db_path = db_path
        self.completed_db_path = completed_db_path
        self.init_databases()
    
    def init_databases(self):
        """Инициализация обеих баз данных"""
        # Основная база
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute('''
                CREATE TABLE IF NOT EXISTS tires (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    contract_number TEXT NOT NULL,
                    client_fio TEXT NOT NULL,
                    client_passport TEXT NOT NULL,
                    manufacturer TEXT NOT NULL,
                    radius TEXT NOT NULL,
                    width TEXT NOT NULL,
                    profile TEXT NOT NULL,
                    is_staggered INTEGER DEFAULT 0,
                    radius2 TEXT,
                    width2 TEXT,
                    profile2 TEXT,
                    season TEXT NOT NULL,
                    description TEXT NOT NULL,
                    created_date TEXT NOT NULL,
                    created_time TEXT NOT NULL,
                    created_datetime TEXT NOT NULL
                )
            ''')
            conn.commit()
        
        # Архивная база
        with sqlite3.connect(self.completed_db_path) as conn:
            c = conn.cursor()
            c.execute('''
                CREATE TABLE IF NOT EXISTS completed_tires (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    contract_number TEXT NOT NULL,
                    client_fio TEXT NOT NULL,
                    client_passport TEXT NOT NULL,
                    manufacturer TEXT NOT NULL,
                    radius TEXT NOT NULL,
                    width TEXT NOT NULL,
                    profile TEXT NOT NULL,
                    season TEXT NOT NULL,
                    description TEXT NOT NULL,
                    created_date TEXT NOT NULL,
                    created_time TEXT NOT NULL,
                    created_datetime TEXT NOT NULL,
                    archived_at TEXT NOT NULL
                )
            ''')
            conn.commit()
    
    def get_next_contract_number(self) -> str:
        """Получить следующий номер договора"""
        def _max_contract_number(db_path: str, table: str) -> int:
            if not Path(db_path).exists():
                return 0
            with sqlite3.connect(db_path) as conn:
                c = conn.cursor()
                c.execute(f"SELECT MAX(CAST(SUBSTR(contract_number, 2) AS INTEGER)) FROM {table}")
                val = c.fetchone()[0]
                return int(val) if val is not None else 0
        
        max_main = _max_contract_number(self.db_path, 'tires')
        max_arch = _max_contract_number(self.completed_db_path, 'completed_tires')
        return f"№{max(max_main, max_arch) + 1}"
    
    def add_tire(self, tire_data: dict) -> bool:
        """Добавить новую шину"""
        kazan_tz = pytz.timezone('Europe/Moscow')
        now = datetime.now(kazan_tz)
        
        query = """
            INSERT INTO tires 
            (contract_number, client_fio, client_passport, manufacturer, radius, width, profile, 
             is_staggered, radius2, width2, profile2, season, description, 
             created_date, created_time, created_datetime)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        params = (
            tire_data['contract_number'],
            tire_data['client_fio'],
            tire_data['client_passport'],
            tire_data['manufacturer'],
            tire_data['radius'],
            tire_data['width'],
            tire_data['profile'],
            1 if tire_data.get('is_staggered', False) else 0,
            tire_data.get('radius2'),
            tire_data.get('width2'),
            tire_data.get('profile2'),
            tire_data['season'],
            tire_data['description'],
            now.strftime("%d.%m.%Y"),
            now.strftime("%H:%M:%S"),
            now.strftime("%d.%m.%Y %H:%M:%S"),
        )
        
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute(query, params)
            conn.commit()
            return True
    
    def find_tires(self, search_term: Optional[str] = None) -> List[Tuple]:
        """Найти шины по поисковому запросу"""
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            
            if search_term:
                pattern = f"%{search_term}%"
                query = """
                    SELECT * FROM tires 
                    WHERE contract_number LIKE ? 
                       OR client_fio LIKE ? 
                       OR client_passport LIKE ?
                       OR manufacturer LIKE ?
                       OR radius LIKE ?
                       OR width LIKE ?
                       OR profile LIKE ?
                       OR description LIKE ?
                    ORDER BY created_datetime DESC
                """
                c.execute(query, (pattern,) * 8)
            else:
                c.execute("SELECT * FROM tires ORDER BY created_datetime DESC")
            
            return c.fetchall()
    
    def find_tire_by_contract(self, contract_number: str) -> Optional[Tuple]:
        """Найти шину по номеру договора"""
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute("SELECT * FROM tires WHERE contract_number = ?", (contract_number,))
            return c.fetchone()
    
    def update_tire_field(self, tire_id: int, field: str, value: str) -> bool:
        """Обновить поле шины"""
        allowed_fields = {"client_fio", "client_passport", "manufacturer", "radius", 
                         "width", "profile", "season", "description"}
        
        if field not in allowed_fields:
            return False
        
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute(f"UPDATE tires SET {field} = ? WHERE id = ?", (value, tire_id))
            conn.commit()
            return c.rowcount > 0
    
    def delete_tire(self, tire_id: int) -> bool:
        """Удалить шину (перенести в архив)"""
        # Сначала находим запись
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute("SELECT * FROM tires WHERE id = ?", (tire_id,))
            tire = c.fetchone()
        
        if not tire:
            return False
        
        # Архивируем
        self._archive_tire(tire)
        
        # Удаляем из основной базы
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute("DELETE FROM tires WHERE id = ?", (tire_id,))
            conn.commit()
            return c.rowcount > 0
    
    def _archive_tire(self, tire_row: Tuple):
        """Перенести запись в архив"""
        try:
            with sqlite3.connect(self.completed_db_path) as conn:
                c = conn.cursor()
                archived_at = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
                
                c.execute("""
                    INSERT INTO completed_tires
                    (contract_number, client_fio, client_passport, manufacturer, 
                     radius, width, profile, season, description,
                     created_date, created_time, created_datetime, archived_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    tire_row[1], tire_row[2], tire_row[3], tire_row[4], tire_row[5],
                    tire_row[6], tire_row[7], tire_row[12], tire_row[13], tire_row[14],
                    tire_row[15], tire_row[16], archived_at
                ))
                conn.commit()
        except Exception as e:
            logger.error(f"Archive error: {e}")
    
    def get_tire_by_id(self, tire_id: int) -> Optional[Tuple]:
        """Получить шину по ID"""
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute("SELECT * FROM tires WHERE id = ?", (tire_id,))
            return c.fetchone()