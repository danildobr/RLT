"""
Утилиты для выполнения запросов к БД
"""

from models import Session
from services.query_builder import build_sql_query
from loguru import logger


def execute_query(query_structure: dict) -> int:
    """
    Выполняет структурированный запрос к БД и возвращает результат
    """
    session = Session()
    try:
        result = build_sql_query(query_structure, session)
        return int(result) if result is not None else 0
    except Exception as e:
        logger.error(f"Ошибка выполнения запроса: {e}")
        raise
    finally:
        session.close()
