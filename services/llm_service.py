import os
import requests
import json
from loguru import logger
from config import YANDEX_CLOUD_API_KEY, YANDEX_CLOUD_FOLDER_ID

# URL для YandexGPT API
YANDEXGPT_URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"


def get_schema_description():
    """Возвращает описание схемы БД для промпта"""
    return """
Схема базы данных для аналитики видео:

1. Таблица 'videos' (итоговая статистика по каждому видео):
   - id (String) - идентификатор видео
   - creator_id (String) - идентификатор креатора
   - video_created_at (DateTime) - дата и время публикации видео
   - views_count (Integer) - финальное количество просмотров
   - likes_count (Integer) - финальное количество лайков
   - comments_count (Integer) - финальное количество комментариев
   - reports_count (Integer) - финальное количество жалоб
   - created_at, updated_at - служебные поля

2. Таблица 'Video_snapshots' (почасовые замеры статистики):
   - id (String) - идентификатор снапшота
   - video_id (String) - ссылка на видео (FK к videos.id)
   - views_count, likes_count, comments_count, reports_count - текущие значения на момент замера
   - delta_views_count, delta_likes_count, delta_comments_count, delta_reports_count - приращения с прошлого замера
   - created_at (DateTime) - время замера (раз в час)

Важно:
- Для подсчета общего количества видео используй таблицу videos
- Для подсчета изменений за период используй таблицу Video_snapshots с полями delta_*
- Для фильтрации по датам используй video_created_at в videos или created_at в Video_snapshots
- Video_snapshots связана с videos через video_id (JOIN)
- Если нужно фильтровать Video_snapshots по creator_id, система автоматически сделает JOIN с videos
- Для фильтрации по времени используй формат "YYYY-MM-DD HH:MM" в date_range (например, "2025-11-28 10:00")
"""


def get_examples():
    """Возвращает примеры запросов и ответов"""
    return """
Примеры запросов:

1. "Сколько всего видео есть в системе?"
   Ответ: {"table": "videos", "operation": "count", "field": "*"}

2. "Сколько видео у креатора с id abc123 вышло с 1 ноября 2025 по 5 ноября 2025?"
   Ответ: {"table": "videos", "operation": "count", "field": "*", "filters": {"creator_id": "abc123", "date_range": {"field": "video_created_at", "from": "2025-11-01", "to": "2025-11-05"}}}

3. "Сколько видео набрало больше 100000 просмотров?"
   Ответ: {"table": "videos", "operation": "count", "field": "*", "filters": {"views_count": {">": 100000}}}

4. "На сколько просмотров в сумме выросли все видео 28 ноября 2025?"
   Ответ: {"table": "Video_snapshots", "operation": "sum", "field": "delta_views_count", "filters": {"date_range": {"field": "created_at", "from": "2025-11-28", "to": "2025-11-28"}}}

5. "Сколько разных видео получали новые просмотры 27 ноября 2025?"
   Ответ: {"table": "Video_snapshots", "operation": "count_distinct", "field": "video_id", "filters": {"date_range": {"field": "created_at", "from": "2025-11-27", "to": "2025-11-27"}, "delta_views_count": {">": 0}}}

6. "На сколько просмотров суммарно выросли все видео креатора с id cd87be38b50b4fdd8342bb3c383f3c7d в промежутке с 10:00 до 15:00 28 ноября 2025 года?"
   Ответ: {"table": "Video_snapshots", "operation": "sum", "field": "delta_views_count", "filters": {"creator_id": "cd87be38b50b4fdd8342bb3c383f3c7d", "date_range": {"field": "created_at", "from": "2025-11-28 10:00", "to": "2025-11-28 15:00"}}}
"""


def parse_natural_language_query(user_query: str) -> dict:
    """
    Преобразует запрос на естественном языке в структурированный JSON
    """
    if not YANDEX_CLOUD_API_KEY or not YANDEX_CLOUD_FOLDER_ID:
        logger.error("Yandex Cloud API ключи не настроены!")
        logger.error(f"API_KEY присутствует: {bool(YANDEX_CLOUD_API_KEY)}")
        logger.error(f"FOLDER_ID присутствует: {bool(YANDEX_CLOUD_FOLDER_ID)}")
        raise ValueError("Yandex Cloud API не настроен")
    
    # Очищаем ключ от пробелов
    api_key_clean = YANDEX_CLOUD_API_KEY.strip()
    
    # Проверяем формат ключа (может быть y0__... или AQVN...)
    if not (api_key_clean.startswith('y0__') or api_key_clean.startswith('AQVN')):
        logger.warning(f"API ключ имеет неожиданный формат. Первые символы: {api_key_clean[:10] if len(api_key_clean) > 10 else api_key_clean}")
    
    logger.debug(f"Используется API ключ длиной {len(api_key_clean)} символов")
    
    # Формируем промпт
    prompt = f"""
Ты - помощник для преобразования запросов на естественном языке в структурированные запросы к базе данных.

{get_schema_description()}

{get_examples()}

Запрос пользователя: "{user_query}"

Преобразуй этот запрос в JSON формат со следующей структурой:
{{
    "table": "videos" или "Video_snapshots",
    "operation": "count" | "sum" | "avg" | "count_distinct",
    "field": "название поля для операции",
    "filters": {{
        "creator_id": "значение" (если указан),
        "date_range": {{
            "field": "video_created_at" или "created_at",
            "from": "YYYY-MM-DD",
            "to": "YYYY-MM-DD"
        }} (если указан период),
        "views_count": {{">": число}} или {{"<": число}} (если есть условие),
        "delta_views_count": {{">": число}} (если нужно фильтровать по приращениям)
    }}
}}

ВАЖНО:
- Если в запросе указана дата в формате "28 ноября 2025", преобразуй в "2025-11-28"
- Если указан период "с 1 по 5 ноября 2025", преобразуй в from: "2025-11-01", to: "2025-11-05"
- Если указано время "с 10:00 до 15:00", добавь его к дате: from: "2025-11-28 10:00", to: "2025-11-28 15:00"
- Если запрос про Video_snapshots и указан creator_id, ВСЕГДА добавляй фильтр creator_id в filters
- Для подсчета общего количества используй operation: "count", field: "*"
- Для подсчета уникальных значений используй operation: "count_distinct"
- Для суммирования используй operation: "sum"
- Отвечай ТОЛЬКО валидным JSON, без дополнительных комментариев
"""

    # Очищаем ключ от пробелов
    api_key_clean = YANDEX_CLOUD_API_KEY.strip()
    
    headers = {
        "Authorization": f"Api-Key {api_key_clean}",
        "Content-Type": "application/json"
    }
    
    data = {
        "modelUri": f"gpt://{YANDEX_CLOUD_FOLDER_ID}/yandexgpt/latest",
        "completionOptions": {
            "stream": False,
            "temperature": 0.3,  # Низкая температура для более точных ответов
            "maxTokens": 1000
        },
        "messages": [
            {
                "role": "user",
                "text": prompt
            }
        ]
    }
    
    try:
        logger.info(f"Отправка запроса к YandexGPT: {user_query[:50]}...")
        response = requests.post(YANDEXGPT_URL, json=data, headers=headers, timeout=30)
        
        if response.status_code != 200:
            logger.error(f"Ошибка YandexGPT API: {response.status_code} - {response.text}")
            logger.error(f"Использованный API ключ (первые 10 символов): {api_key_clean[:10]}...")
            logger.error(f"Использованный Folder ID: {YANDEX_CLOUD_FOLDER_ID}")
            
            if response.status_code == 401:
                error_msg = (
                    "Ошибка авторизации (401). Проверьте:\n"
                    "1. Правильность API ключа в .env файле\n"
                    "2. Нет ли лишних пробелов в ключе\n"
                    "3. Не истек ли срок действия ключа\n"
                    "4. Правильность Folder ID"
                )
                logger.error(error_msg)
                raise Exception(error_msg)
            
            raise Exception(f"YandexGPT API вернул ошибку: {response.status_code}")
        
        result = response.json()
        
        if "result" not in result or "alternatives" not in result["result"]:
            logger.error(f"Неожиданный формат ответа: {result}")
            raise Exception("Неожиданный формат ответа от YandexGPT")
        
        answer_text = result["result"]["alternatives"][0]["message"]["text"].strip()
        
        # Извлекаем JSON из ответа (может быть обернут в markdown код)
        if "```json" in answer_text:
            answer_text = answer_text.split("```json")[1].split("```")[0].strip()
        elif "```" in answer_text:
            answer_text = answer_text.split("```")[1].split("```")[0].strip()
        
        # Парсим JSON
        try:
            query_structure = json.loads(answer_text)
            logger.info(f"Получена структура запроса: {query_structure}")
            return query_structure
        except json.JSONDecodeError as e:
            logger.error(f"Ошибка парсинга JSON: {e}\nОтвет: {answer_text}")
            raise Exception(f"Не удалось распарсить ответ LLM как JSON: {answer_text}")
            
    except requests.exceptions.RequestException as e:
        logger.error(f"Ошибка соединения с YandexGPT: {e}")
        raise Exception(f"Ошибка соединения с YandexGPT: {e}")
    except Exception as e:
        logger.error(f"Ошибка при работе с YandexGPT: {e}")
        raise

