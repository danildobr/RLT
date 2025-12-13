
set -e

echo "=== Запуск инициализации контейнера ==="
echo "Текущая директория: $(pwd)"
echo "Содержимое:"
ls -la

# Ждем пока бада данных станет доступной
echo "Ожидание доступности PostgreSQL..."
until PGPASSWORD=$POSTGRES_PASSWORD pg_isready -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" -d "$POSTGRES_DB"; do
  echo "База данных недоступна, ждем 5 секунд..."
  sleep 5
done

echo "✅ База данных доступна"

# Создаем таблицы БД

echo "Создание таблиц в базе данных..."
python init_db.py
sleep 5

# Загружаем данные из JSON если файл существует
if [ -f "videos.json" ]; then
    echo "Обнаружен файл videos.json, загружаем данные..."
    python skript_parser.py
else
    echo "Файл videos.json не найден, пропускаем загрузку данных"
fi

# Запускаем бота
echo "Запуск Telegram бота..."
exec python TG_bot.py