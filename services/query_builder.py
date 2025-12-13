from sqlalchemy import text, func, and_, or_
from loguru import logger
from services.date_parser import parse_russian_date, parse_date_range
from datetime import datetime


def build_sql_query(query_structure: dict, session):
    """
    Строит и выполняет SQL-запрос на основе структурированного запроса
    
    Args:
        query_structure: Структурированный запрос от LLM
        session: SQLAlchemy session
        
    Returns:
        Результат запроса (число)
    """
    table = query_structure.get("table", "videos")
    operation = query_structure.get("operation", "count")
    field = query_structure.get("field", "*")
    filters = query_structure.get("filters", {})
    
    logger.info(f"Построение запроса: table={table}, operation={operation}, field={field}, filters={filters}")
    
    # Импортируем модели
    from models import Videos, Video_snapshots
    
    # Выбираем модель
    if table == "videos":
        model = Videos
        base_query = session.query(model)
    elif table == "Video_snapshots":
        model = Video_snapshots
        # Если нужен фильтр по creator_id для Video_snapshots, делаем JOIN с Videos
        if "creator_id" in filters:
            base_query = session.query(model).join(Videos, model.video_id == Videos.id)
        else:
            base_query = session.query(model)
    else:
        raise ValueError(f"Неизвестная таблица: {table}")
    
    # Применяем фильтры
    conditions = []
    
    # Фильтр по creator_id
    if "creator_id" in filters:
        if table == "videos":
            conditions.append(model.creator_id == filters["creator_id"])
        elif table == "Video_snapshots":
            # Для Video_snapshots фильтруем через JOIN с Videos
            conditions.append(Videos.creator_id == filters["creator_id"])
    
    # Фильтр по датам
    if "date_range" in filters:
        date_range = filters["date_range"]
        date_field_name = date_range.get("field", "created_at")
        date_from = date_range.get("from")
        date_to = date_range.get("to")
        
        if date_field_name == "video_created_at" and hasattr(model, "video_created_at"):
            date_field = model.video_created_at
        elif date_field_name == "created_at" and hasattr(model, "created_at"):
            date_field = model.created_at
        else:
            date_field = model.created_at
        
        if date_from:
            # Проверяем, есть ли время в строке даты
            if " " in date_from and ":" in date_from:
                # Дата с временем: "2025-11-28 10:00"
                date_from_obj = parse_russian_date(date_from.split()[0], date_from.split()[1])
            else:
                date_from_obj = parse_russian_date(date_from)
            conditions.append(date_field >= date_from_obj)
        
        if date_to:
            # Проверяем, есть ли время в строке даты
            if " " in date_to and ":" in date_to:
                # Дата с временем: "2025-11-28 15:00"
                date_to_obj = parse_russian_date(date_to.split()[0], date_to.split()[1])
            else:
                date_to_obj = parse_russian_date(date_to)
                # Добавляем время 23:59:59 для включения всего дня, если время не указано
                date_to_obj = date_to_obj.replace(hour=23, minute=59, second=59)
            conditions.append(date_field <= date_to_obj)
    
    # Фильтр по views_count
    if "views_count" in filters:
        views_filter = filters["views_count"]
        if isinstance(views_filter, dict):
            if ">" in views_filter:
                conditions.append(model.views_count > views_filter[">"])
            elif "<" in views_filter:
                conditions.append(model.views_count < views_filter["<"])
            elif ">=" in views_filter:
                conditions.append(model.views_count >= views_filter[">="])
            elif "<=" in views_filter:
                conditions.append(model.views_count <= views_filter["<="])
            elif "==" in views_filter or "=" in views_filter:
                val = views_filter.get("==") or views_filter.get("=")
                conditions.append(model.views_count == val)
    
    # Фильтр по delta_views_count
    if "delta_views_count" in filters:
        delta_filter = filters["delta_views_count"]
        if isinstance(delta_filter, dict):
            if ">" in delta_filter:
                conditions.append(model.delta_views_count > delta_filter[">"])
            elif "<" in delta_filter:
                conditions.append(model.delta_views_count < delta_filter["<"])
            elif ">=" in delta_filter:
                conditions.append(model.delta_views_count >= delta_filter[">="])
            elif "<=" in delta_filter:
                conditions.append(model.delta_views_count <= delta_filter["<="])
    
    # Применяем условия
    if conditions:
        base_query = base_query.filter(and_(*conditions))
    
    # Выполняем операцию
    if operation == "count":
        if field == "*":
            result = base_query.count()
        else:
            # Подсчет по конкретному полю (исключая NULL)
            field_attr = getattr(model, field, None)
            if field_attr:
                result = base_query.filter(field_attr.isnot(None)).count()
            else:
                result = base_query.count()
    
    elif operation == "count_distinct":
        field_attr = getattr(model, field, None)
        if field_attr:
            result = base_query.distinct(field_attr).count()
        else:
            result = base_query.count()
    
    elif operation == "sum":
        field_attr = getattr(model, field, None)
        if field_attr:
            # Для sum нужно использовать тот же базовый запрос с JOIN, если он есть
            if table == "Video_snapshots" and "creator_id" in filters:
                sum_query = session.query(func.sum(field_attr)).join(Videos, model.video_id == Videos.id)
            else:
                sum_query = session.query(func.sum(field_attr))
            if conditions:
                sum_query = sum_query.filter(and_(*conditions))
            result = sum_query.scalar() or 0
        else:
            result = 0
    
    elif operation == "avg":
        field_attr = getattr(model, field, None)
        if field_attr:
            # Для avg нужно использовать тот же базовый запрос с JOIN, если он есть
            if table == "Video_snapshots" and "creator_id" in filters:
                avg_query = session.query(func.avg(field_attr)).join(Videos, model.video_id == Videos.id)
            else:
                avg_query = session.query(func.avg(field_attr))
            if conditions:
                avg_query = avg_query.filter(and_(*conditions))
            result = avg_query.scalar() or 0
        else:
            result = 0
    
    else:
        raise ValueError(f"Неизвестная операция: {operation}")
    
    logger.info(f"Результат запроса: {result}")
    return result
