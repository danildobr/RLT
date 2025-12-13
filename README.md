# Telegram-бот для аналитики по видео

Telegram-бот для аналитики статистики видео на основе запросов на естественном языке. Использует YandexGPT для понимания запросов и PostgreSQL для хранения данных.

## Возможности

- Аналитика статистики видео на естественном языке
- Поддержка сложных запросов с фильтрацией по датам, времени, креаторам
- Интеграция с YandexGPT для понимания запросов
- Автоматическое преобразование запросов в SQL

## Установка и запуск

### 1. Клонирование репозитория

```bash
git clone <https://github.com/danildobr/RLT>
cd <project-directory>
```

### 2. Настройка переменных окружения

Создайте файл `.env` в корне проекта:

```env
# Telegram Bot
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here

# PostgreSQL Database
POSTGRES_USER=your_postgres_user
POSTGRES_PASSWORD=your_postgres_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5431
POSTGRES_DB=your_database_name

# Yandex Cloud LLM
YANDEX_CLOUD_API_KEY=your_yandex_cloud_api_key
YANDEX_CLOUD_FOLDER_ID=your_folder_id
```

### 3. Запуск через Docker Compose

```bash
docker-compose up -d

# Просмотр логов
docker-compose logs -f bot

# Остановка
docker-compose down
```

**Примечание:** При первом запуске бот автоматически инициализирует таблицы БД.

### 4. Инициализация базы данных

**Автоматическая инициализация:** При первом запуске бот автоматически создаст таблицы БД.

**Загрузка данных из JSON (опционально):**

Если у вас есть файл `videos.json` с данными, загрузите их:

```bash
# Автоматическая загрузка (рекомендуется)
chmod +x docker-init.sh
./docker-init.sh

# Или вручную
docker-compose exec bot python skript_parser.py
```

**Примечание:** Файл `videos.json` должен находиться в корне проекта.

## Локальный запуск (без Docker)

### 1. Установка зависимостей

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows

pip install -r requirements.txt
```

### 2. Настройка базы данных

```bash
# Запуск PostgreSQL через Docker
docker-compose up -d db

# Инициализация таблиц
python init_db.py

# Загрузка данных
python skript_parser.py
```

### 3. Запуск бота

```bash
python TG_bot.py
```

## Примеры запросов

- "Сколько всего видео есть в системе?"
- "Сколько видео у креатора с id abc123 вышло с 1 ноября 2025 по 5 ноября 2025?"
- "Сколько видео набрало больше 100000 просмотров?"
- "На сколько просмотров в сумме выросли все видео 28 ноября 2025?"
- "Сколько разных видео получали новые просмотры 27 ноября 2025?"
- "На сколько просмотров суммарно выросли все видео креатора с id cd87be38b50b4fdd8342bb3c383f3c7d в промежутке с 10:00 до 15:00 28 ноября 2025 года?"

## Структура базы данных

### Таблица `videos`
Итоговая статистика по каждому видео:
- `id` - идентификатор видео
- `creator_id` - идентификатор креатора
- `video_created_at` - дата публикации
- `views_count`, `likes_count`, `comments_count`, `reports_count` - метрики

### Таблица `Video_snapshots`
Почасовые замеры статистики:
- `id` - идентификатор снапшота
- `video_id` - ссылка на видео
- `views_count`, `likes_count`, etc. - текущие значения
- `delta_views_count`, `delta_likes_count`, etc. - приращения
- `created_at` - время замера

## Подход к преобразованию запросов

1. **LLM (YandexGPT)** получает запрос на естественном языке
2. Преобразует его в структурированный JSON с полями:
   - `table` - таблица (videos или Video_snapshots)
   - `operation` - операция (count, sum, avg, count_distinct)
   - `field` - поле для операции
   - `filters` - фильтры (creator_id, date_range, условия)
3. **query_builder** строит SQL-запрос на основе структуры
4. Выполняется запрос к PostgreSQL
5. Возвращается числовой результат

### Промпт для LLM

Промпт включает:
- Описание схемы БД
- Примеры запросов и ответов
- Правила преобразования дат и времени
- Инструкции по работе с JOIN для фильтрации по creator_id

## Логирование

Логи сохраняются в файл `bot.log` и выводятся в консоль.

## Разработка

### Структура проекта

```
.
├── TG_bot.py              # Основной файл бота
├── config.py              # Конфигурация
├── models.py              # Модели БД
├── init_db.py             # Инициализация БД
├── skript_parser.py       # Парсинг JSON и загрузка в БД
├── docker-compose.yml     # Docker Compose конфигурация
├── Dockerfile             # Docker образ для бота
├── requirements.txt       # Python зависимости
├── handlers/              # Обработчики сообщений
│   └── message_handler.py
├── services/              # Сервисы
│   ├── llm_service.py     # Работа с YandexGPT
│   ├── date_parser.py    # Парсинг дат
│   └── query_builder.py  # Построение SQL
└── utils/                 # Утилиты
    └── db_queries.py      # Выполнение запросов
```
