
import os
import requests
from dotenv import load_dotenv

load_dotenv()

# Получаем ключи из .env
API_KEY = os.getenv('YANDEX_CLOUD_API_KEY')
FOLDER_ID = os.getenv('YANDEX_CLOUD_FOLDER_ID')

print("=" * 50)
print("Тест подключения к YandexGPT API")
print("=" * 50)
print(f"API Key: {API_KEY[:20]}..." if API_KEY else "API Key: НЕ НАЙДЕН")
print(f"Folder ID: {FOLDER_ID}")
print("=" * 50)

if not API_KEY or not FOLDER_ID:
    print("❌ ОШИБКА: Не найдены API_KEY или FOLDER_ID в .env файле!")
    exit(1)

# URL для YandexGPT API
# Правильный endpoint согласно документации Yandex Cloud
url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"

# Заголовки запроса
headers = {
    "Authorization": f"Api-Key {API_KEY}",
    "Content-Type": "application/json"
}

# Тело запроса
data = {
    "modelUri": f"gpt://{FOLDER_ID}/yandexgpt/latest",
    "completionOptions": {
        "stream": False,
        "temperature": 0.6,
        "maxTokens": 2000  # Должно быть числом, а не строкой
    },
    "messages": [
        {
            "role": "user",
            "text": "сколько время по твоим часам?"
        }
    ]
}

print("\nОтправляю запрос к YandexGPT...")
print(f"URL: {url}")
print(f"Модель URI: gpt://{FOLDER_ID}/yandexgpt/latest")
print(f"\nПроверка формата ключей:")
print(f"  - API Key начинается с 'y0__': {API_KEY.startswith('y0__') if API_KEY else False}")
print(f"  - API Key длина: {len(API_KEY) if API_KEY else 0} символов")
print(f"  - Folder ID: {FOLDER_ID}")
print(f"  - Folder ID длина: {len(FOLDER_ID) if FOLDER_ID else 0} символов")
print(f"\nФормат запроса:")
print(f"  - Authorization: Api-Key {API_KEY[:10]}...")
print(f"  - modelUri: gpt://{FOLDER_ID}/yandexgpt/latest")
print()

try:
    response = requests.post(url, json=data, headers=headers, timeout=30)
    
    print(f"Статус код: {response.status_code}")
    print(f"Ответ сервера: {response.text[:200]}...")
    print()
    
    if response.status_code == 200:
        try:
            result = response.json()
            if "result" in result and "alternatives" in result["result"]:
                answer = result["result"]["alternatives"][0]["message"]["text"]
                print("✅ УСПЕХ! API работает!")
                print(f"Ответ от модели: {answer}")
            else:
                print("⚠️ Получен ответ, но структура неожиданная:")
                print(result)
        except ValueError as e:
            print("❌ ОШИБКА: Не удалось распарсить JSON ответ")
            print(f"Ответ сервера: {response.text}")
    else:
        print("❌ ОШИБКА при запросе к API")
        print(f"Статус: {response.status_code}")
        print(f"Полный ответ сервера:")
        print(response.text)
        try:
            error_data = response.json()
            print(f"\nРаспарсенный JSON ошибки:")
            import json
            print(json.dumps(error_data, indent=2, ensure_ascii=False))
        except:
            pass
        
except requests.exceptions.RequestException as e:
    print(f"❌ ОШИБКА соединения: {e}")
except Exception as e:
    print(f"❌ НЕОЖИДАННАЯ ОШИБКА: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 50)