import json
from datetime import datetime
from loguru import logger
from models import Videos, Video_snapshots, Session
from sqlalchemy.exc import IntegrityError

def parse_datetime(date_string):
    """Парсит строку даты в datetime объект."""
    if not date_string:
        return datetime.now()
    
    # Убираем timezone для упрощения
    date_string = date_string.replace('+00:00', '').replace('Z', '')
    
    # Пробуем использовать fromisoformat (Python 3.7+)
    try:
        return datetime.fromisoformat(date_string)
    except ValueError:
        pass
    
    # Fallback для разных форматов ISO
    formats = [
        '%Y-%m-%dT%H:%M:%S.%f',  # С миллисекундами: 2025-11-26T11:00:08.983295
        '%Y-%m-%dT%H:%M:%S',     # Без миллисекунд: 2025-10-20T06:56:55
        '%Y-%m-%d %H:%M:%S.%f',  # С пробелом и миллисекундами
        '%Y-%m-%d %H:%M:%S',     # С пробелом без миллисекунд
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_string, fmt)
        except ValueError:
            continue
    
    # Если ничего не подошло, возвращаем текущее время
    logger.warning(f"Не удалось распарсить дату: {date_string}, используется текущее время")
    return datetime.now()

def load_json_data(file_path='videos.json'):
    """Загружает данные из JSON файла."""
    logger.info(f"Загрузка данных из {file_path}...")
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    logger.info(f"Загружено {len(data.get('videos', []))} видео")
    return data.get('videos', [])

def import_videos_to_db(videos_data, batch_size=100):
    """
    Импортирует видео и их снимки в базу данных.
    """
    session = Session()
    videos_created = 0
    videos_skipped = 0
    snapshots_created = 0
    snapshots_skipped = 0
    
    try:
        logger.info("Начинаю импорт данных...")
        
        # Обрабатываем видео батчами
        for i in range(0, len(videos_data), batch_size):
            batch = videos_data[i:i + batch_size]
            video_objects = []
            snapshot_objects = []
            
            for video_data in batch:
                try:
                    # Создаем объект Video
                    video = Videos(
                        id=video_data['id'],
                        creator_id=video_data['creator_id'],
                        video_created_at=parse_datetime(video_data['video_created_at']),
                        views_count=video_data.get('views_count', 0),
                        likes_count=video_data.get('likes_count', 0),
                        comments_count=video_data.get('comments_count', 0),
                        reports_count=video_data.get('reports_count', 0),
                        created_at=parse_datetime(video_data.get('created_at', datetime.now().isoformat())),
                        updated_at=parse_datetime(video_data.get('updated_at', datetime.now().isoformat()))
                    )
                    video_objects.append(video)
                    
                    # Создаем объекты Video_snapshots
                    for snapshot_data in video_data.get('snapshots', []):
                        snapshot = Video_snapshots(
                            id=snapshot_data['id'],
                            video_id=snapshot_data['video_id'],
                            views_count=snapshot_data.get('views_count', 0),
                            likes_count=snapshot_data.get('likes_count', 0),
                            comments_count=snapshot_data.get('comments_count', 0),
                            reports_count=snapshot_data.get('reports_count', 0),
                            delta_views_count=snapshot_data.get('delta_views_count', 0),
                            delta_likes_count=snapshot_data.get('delta_likes_count', 0),
                            delta_comments_count=snapshot_data.get('delta_comments_count', 0),
                            delta_reports_count=snapshot_data.get('delta_reports_count', 0),
                            created_at=parse_datetime(snapshot_data.get('created_at', datetime.now().isoformat())),
                            updated_at=parse_datetime(snapshot_data.get('updated_at', datetime.now().isoformat()))
                        )
                        snapshot_objects.append(snapshot)
                
                except KeyError as e:
                    logger.warning(f"Пропущено видео из-за отсутствующего поля: {e}")
                    continue
                except Exception as e:
                    logger.error(f"Ошибка при обработке видео {video_data.get('id', 'unknown')}: {e}")
                    continue
            
            # Bulk insert для видео
            if video_objects:
                try:
                    session.bulk_save_objects(video_objects, update_changed_only=False)
                    session.commit()
                    videos_created += len(video_objects)
                    logger.info(f"Импортировано {videos_created} видео...")
                except IntegrityError:
                    session.rollback()
                    # Если есть дубликаты, добавляем по одному
                    for video in video_objects:
                        try:
                            session.merge(video)  # merge обновит существующую запись или создаст новую
                            session.commit()
                            videos_created += 1
                        except IntegrityError:
                            session.rollback()
                            videos_skipped += 1
                            logger.debug(f"Видео {video.id} уже существует, пропущено")
            
            # Bulk insert для снимков
            if snapshot_objects:
                try:
                    session.bulk_save_objects(snapshot_objects, update_changed_only=False)
                    session.commit()
                    snapshots_created += len(snapshot_objects)
                    logger.info(f"Импортировано {snapshots_created} снимков...")
                except IntegrityError:
                    session.rollback()
                    # Если есть дубликаты, добавляем по одному
                    for snapshot in snapshot_objects:
                        try:
                            session.merge(snapshot)
                            session.commit()
                            snapshots_created += 1
                        except IntegrityError:
                            session.rollback()
                            snapshots_skipped += 1
                            logger.debug(f"Снимок {snapshot.id} уже существует, пропущен")
        
        logger.info("=" * 50)
        logger.info("Импорт завершен!")
        logger.info(f"Видео создано: {videos_created}")
        logger.info(f"Видео пропущено (дубликаты): {videos_skipped}")
        logger.info(f"Снимков создано: {snapshots_created}")
        logger.info(f"Снимков пропущено (дубликаты): {snapshots_skipped}")
        logger.info("=" * 50)
        
    except Exception as e:
        session.rollback()
        logger.error(f"Критическая ошибка при импорте: {e}")
        raise
    finally:
        session.close()

def main():
    """Основная функция."""
    try:
        # Загружаем данные из JSON
        videos_data = load_json_data('videos.json')
        
        if not videos_data:
            logger.warning("Нет данных для импорта!")
            return
        
        # Импортируем в БД
        import_videos_to_db(videos_data, batch_size=100)
        
    except FileNotFoundError:
        logger.error("Файл videos.json не найден!")
    except Exception as e:
        logger.error(f"Ошибка: {e}")
        raise

if __name__ == "__main__":
    main()