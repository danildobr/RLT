from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from loguru import logger
from services.llm_service import parse_natural_language_query
from utils.db_queries import execute_query

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message):
    """Обработчик команды /start"""
    await message.answer(
        "Привет! Я бот для аналитики по видео.\n\n"
        "Задавайте вопросы на русском языке, например:\n"
        "• Сколько всего видео есть в системе?\n"
        "• Сколько видео у креатора с id ... вышло с 1 ноября 2025 по 5 ноября 2025?\n"
        "• Сколько видео набрало больше 100000 просмотров?\n"
        "• На сколько просмотров в сумме выросли все видео 28 ноября 2025?"
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Обработчик команды /help"""
    await message.answer(
        "Примеры запросов:\n\n"
        "1. Подсчет видео:\n"
        "   • Сколько всего видео есть в системе?\n"
        "   • Сколько видео у креатора с id abc123?\n\n"
        "2. Фильтрация по датам:\n"
        "   • Сколько видео вышло с 1 ноября 2025 по 5 ноября 2025?\n"
        "   • Сколько видео вышло 28 ноября 2025?\n\n"
        "3. Фильтрация по метрикам:\n"
        "   • Сколько видео набрало больше 100000 просмотров?\n\n"
        "4. Аналитика по изменениям:\n"
        "   • На сколько просмотров в сумме выросли все видео 28 ноября 2025?\n"
        "   • Сколько разных видео получали новые просмотры 27 ноября 2025?"
    )


@router.message(F.text)
async def handle_text_message(message: Message):
    """Обработчик текстовых сообщений"""
    user_query = message.text.strip()
    
    if not user_query:
        await message.answer("Пожалуйста, задайте вопрос.")
        return
    
    try:
        # # Показываем, что бот обрабатывает запрос
        # await message.answer("Обрабатываю запрос...")
        
        # Преобразуем запрос на естественном языке в структурированный запрос
        logger.info(f"Получен запрос от пользователя {message.from_user.id}: {user_query}")
        query_structure = parse_natural_language_query(user_query)
        
        # Выполняем запрос к БД
        result = execute_query(query_structure)
        
        # Отправляем результат
        await message.answer(str(result))
        logger.info(f"Отправлен ответ пользователю {message.from_user.id}: {result}")
        
    except Exception as e:
        logger.error(f"Ошибка при обработке запроса: {e}")
        await message.answer(
            f"Произошла ошибка при обработке запроса.\n"
            f"Попробуйте переформулировать вопрос или обратитесь к администратору."
        )
