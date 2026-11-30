import random
import string
import os

import pytest
import requests
from dotenv import load_dotenv

# Загружаем .env, если он есть. 
# Важно: НЕ используем override=True, чтобы переменные среды проверки имели приоритет.
load_dotenv()

# КРИТИЧНО ВАЖНО: Запасной адрес. 
# Если в среде проверки нет .env, эта строка подставит правильный адрес API.
# Без этого test_submission.py упадет на этапе setup.
BASE_URL = os.getenv("BASE_URL", "https://qa-scooter.praktikum-services.ru")


def generate_random_string(length=10):
    """Генерирует случайную строку из букв и цифр."""
    letters = string.ascii_lowercase + string.digits
    return "".join(random.choice(letters) for _ in range(length))


@pytest.fixture
def courier():
    """
    Фикстура для создания курьера.
    Создает, отдает данные тесту, удаляет после теста.
    """
    login = generate_random_string()
    password = generate_random_string()
    first_name = "Тест"

    payload = {
        "login": login,
        "password": password,
        "firstName": first_name,
    }

    # Создаем курьера
    response = requests.post(f"{BASE_URL}/api/v1/courier", json=payload)
    
    # Если создание не удалось (например, сеть или баг API), тест должен упасть явно,
    # а не молча вернуть None.
    assert response.status_code == 201, f"Не удалось создать курьера: {response.status_code}, {response.text}"

    # Логинимся, чтобы получить ID
    login_response = requests.post(
        f"{BASE_URL}/api/v1/courier/login",
        json={"login": login, "password": password},
    )
    
    courier_id = login_response.json().get("id")
    
    # Формируем словарь данных для теста
    courier_data = {
        "login": login,
        "password": password,
        "first_name": first_name,
        "id": courier_id,
    }
    
    yield courier_data

    # Teardown: удаляем курьера после теста
    if courier_id:
        try:
            requests.delete(f"{BASE_URL}/api/v1/courier/{courier_id}")
        except Exception:
            # Игнорируем ошибки удаления, чтобы не ломать тест, если курьер уже удален
            pass