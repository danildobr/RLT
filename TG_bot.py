import asyncio
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from loguru import logger
from config import TOKEN
from handlers.message_handler import router

# Настройка логирования
logger.add(
    "bot.log",
    rotation="10 MB",
    retention="7 days",
    level="INFO"
)


async def main():
    """Основная функция запуска бота"""
    if not TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN не найден в .env файле!")
        raise ValueError("TELEGRAM_BOT_TOKEN не настроен")
    
    # Создаем бота и диспетчер
    bot = Bot(
        token=TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()
    
    # Регистрируем роутеры
    dp.include_router(router)
    
    logger.info("Бот запущен и готов к работе")
    
    # Запускаем бота
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except Exception as e:
        logger.error(f"Ошибка при работе бота: {e}")
        raise
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")

