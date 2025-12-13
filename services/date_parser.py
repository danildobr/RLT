"""
Парсер дат на русском языке
Преобразует даты вида "28 ноября 2025" в datetime объекты
"""

import re
from typing import Tuple
from datetime import datetime
from loguru import logger

# Словари для месяцев
MONTHS_RU = {
    'января': 1, 'февраля': 2, 'марта': 3, 'апреля': 4,
    'мая': 5, 'июня': 6, 'июля': 7, 'августа': 8,
    'сентября': 9, 'октября': 10, 'ноября': 11, 'декабря': 12,
    'январь': 1, 'февраль': 2, 'март': 3, 'апрель': 4,
    'май': 5, 'июнь': 6, 'июль': 7, 'август': 8,
    'сентябрь': 9, 'октябрь': 10, 'ноябрь': 11, 'декабрь': 12
}


def parse_russian_date(date_string: str, time_string: str = None) -> datetime:
    """
    Парсит дату на русском языке с опциональным временем
    
    Примеры:
    - "28 ноября 2025" -> datetime(2025, 11, 28, 0, 0, 0)
    - "1 ноября 2025" -> datetime(2025, 11, 1, 0, 0, 0)
    - "2025-11-28" -> datetime(2025, 11, 28, 0, 0, 0)
    - "28 ноября 2025", "10:00" -> datetime(2025, 11, 28, 10, 0, 0)
    """
    if not date_string:
        return datetime.now()
    
    date_string = date_string.strip().lower()
    
    # Парсим время, если указано
    hour = 0
    minute = 0
    if time_string:
        time_match = re.match(r'(\d{1,2}):(\d{2})', time_string.strip())
        if time_match:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2))
    
    # Если уже в формате YYYY-MM-DD
    if re.match(r'^\d{4}-\d{2}-\d{2}$', date_string):
        dt = datetime.strptime(date_string, '%Y-%m-%d')
        return dt.replace(hour=hour, minute=minute)
    
    # Паттерн: "28 ноября 2025" или "1 ноября 2025"
    pattern = r'(\d{1,2})\s+([а-я]+)\s+(\d{4})'
    match = re.search(pattern, date_string)
    
    if match:
        day = int(match.group(1))
        month_name = match.group(2)
        year = int(match.group(3))
        
        if month_name in MONTHS_RU:
            month = MONTHS_RU[month_name]
            try:
                return datetime(year, month, day, hour, minute)
            except ValueError as e:
                logger.warning(f"Ошибка парсинга даты {date_string}: {e}")
                return datetime.now()
    
    # Если не удалось распарсить, пробуем стандартные форматы
    formats = [
        '%Y-%m-%d',
        '%d.%m.%Y',
        '%d/%m/%Y',
        '%Y-%m-%d %H:%M:%S'
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_string, fmt)
        except ValueError:
            continue
    
    logger.warning(f"Не удалось распарсить дату: {date_string}, используется текущая дата")
    return datetime.now()


def parse_date_range(date_string: str) -> Tuple[datetime, datetime]:
    """
    Парсит диапазон дат на русском языке
    
    Примеры:
    - "с 1 по 5 ноября 2025" -> (datetime(2025, 11, 1), datetime(2025, 11, 5))
    - "с 1 ноября 2025 по 5 ноября 2025" -> (datetime(2025, 11, 1), datetime(2025, 11, 5))
    """
    date_string = date_string.strip().lower()
    
    # Паттерн: "с 1 по 5 ноября 2025"
    pattern1 = r'с\s+(\d{1,2})\s+по\s+(\d{1,2})\s+([а-я]+)\s+(\d{4})'
    match1 = re.search(pattern1, date_string)
    
    if match1:
        day_from = int(match1.group(1))
        day_to = int(match1.group(2))
        month_name = match1.group(3)
        year = int(match1.group(4))
        
        if month_name in MONTHS_RU:
            month = MONTHS_RU[month_name]
            return datetime(year, month, day_from), datetime(year, month, day_to)
    
    # Паттерн: "с 1 ноября 2025 по 5 ноября 2025"
    pattern2 = r'с\s+(\d{1,2})\s+([а-я]+)\s+(\d{4})\s+по\s+(\d{1,2})\s+([а-я]+)\s+(\d{4})'
    match2 = re.search(pattern2, date_string)
    
    if match2:
        day_from = int(match2.group(1))
        month_from_name = match2.group(2)
        year_from = int(match2.group(3))
        day_to = int(match2.group(4))
        month_to_name = match2.group(5)
        year_to = int(match2.group(6))
        
        if month_from_name in MONTHS_RU and month_to_name in MONTHS_RU:
            month_from = MONTHS_RU[month_from_name]
            month_to = MONTHS_RU[month_to_name]
            return datetime(year_from, month_from, day_from), datetime(year_to, month_to, day_to)
    
    # Если не диапазон, пробуем как одну дату
    single_date = parse_russian_date(date_string)
    return single_date, single_date
