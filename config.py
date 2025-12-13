import os
from urllib.parse import quote_plus 
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
DATABASE_URL = os.getenv('DATABASE_URL')

# Yandex Cloud LLM настройки
YANDEX_CLOUD_API_KEY = os.getenv('YANDEX_CLOUD_API_KEY')
YANDEX_CLOUD_FOLDER_ID = os.getenv('YANDEX_CLOUD_FOLDER_ID')

user = os.getenv("POSTGRES_USER")
password = os.getenv("POSTGRES_PASSWORD")
host = os.getenv("POSTGRES_HOST", "localhost")
port = os.getenv("POSTGRES_PORT", "5431")  # Порт по умолчанию для docker-compose
db = os.getenv("POSTGRES_DB")

encoded_password = quote_plus(password) if password else ""
DATABASE_URL = f"postgresql://{user}:{encoded_password}@{host}:{port}/{db}"
engine = create_engine(DATABASE_URL)

