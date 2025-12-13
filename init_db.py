from models import Base
from config import engine
from loguru import logger


def init_db():
    """
    Создает все таблицы в базе данных.
    Если таблицы уже существуют, они будут пропущены.
    """
    try:
        logger.info("Начинаю инициализацию базы данных...")
        
        # Создаем все таблицы
        Base.metadata.create_all(engine)
        
        logger.info("База данных успешно инициализирована!")
        logger.info("Созданные таблицы:")
        for table_name in Base.metadata.tables.keys():
            logger.info(f"  - {table_name}")
            
    except Exception as e:
        logger.error(f"Ошибка при инициализации базы данных: {e}")
        raise

if __name__ == "__main__":
    init_db()