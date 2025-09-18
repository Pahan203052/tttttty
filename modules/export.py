import pandas as pd
import openpyxl
import sqlite3
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(name)

class ExcelExporter:
@staticmethod
def export_to_excel(db_path: str, output_file: str = 'шины_база.xlsx') -> bool:
"""Экспортировать базу данных в Excel"""
try:
if not Path(db_path).exists():
logger.warning(f"Database file {db_path} does not exist")
return False
        with sqlite3.connect(db_path) as conn:
            df = pd.read_sql_query("SELECT * FROM tires ORDER BY contract_number", conn)
            
            if df.empty:
                logger.warning("Database is empty, nothing to export")
                return False
            
            # Переименовываем колонки
            column_mapping = {
                'id': 'ID',
                'contract_number': 'Номер договора',
                'client_fio': 'ФИО клиента',
                'client_passport': 'Паспорт',
                'manufacturer': 'Производитель',
                'radius': 'Радиус',
                'width': 'Ширина',
                'profile': 'Профиль',
                'is_staggered': 'Разноширокий',
                'radius2': 'Радиус 2',
                'width2': 'Ширина 2',
                'profile2': 'Профиль 2',
                'season': 'Сезон',
                'description': 'Описание',
                'created_date': 'Дата создания',
                'created_time': 'Время создания',
                'created_datetime': 'Дата и время',
            }
            
            df.rename(columns=column_mapping, inplace=True)
            
            # Сохраняем в Excel
            with pd.ExcelWriter(output_file, engine='openpyxl', mode='w') as writer:
                df.to_excel(writer, sheet_name="Шины", index=False)
                ws = writer.sheets["Шины"]
                
                # Настраиваем ширину колонок
                for idx, col in enumerate(df.columns, 1):
                    column_letter = openpyxl.utils.get_column_letter(idx)
                    max_len = max(df[col].astype(str).map(len).max(), len(str(col)))
                    ws.column_dimensions[column_letter].width = min(max_len + 2, 50)
                
                # Добавляем автофильтр
                if len(df) > 0:
                    last_col = openpyxl.utils.get_column_letter(len(df.columns))
                    ws.auto_filter.ref = f"A1:{last_col}{len(df)+1}"
            
            logger.info(f"Файл '{output_file}' успешно создан")
            return True
            
    except Exception as e:
        logger.error(f"Export error: {e}")
        return False