import os
import uuid

import pytest
import requests
from dotenv import load_dotenv

# Загружаем переменные из .env, если файл есть
load_dotenv()

DEFAULT_BASE_URL = "https://qa-scooter.education-services.ru"


def get_base_url():
    """
    Возвращает BASE_URL из переменных окружения.
    Если переменная не задана, возвращает адрес учебного стенда по умолчанию.
    Это нужно, чтобы тесты проходили в среде проверяющей системы.
    """
    return os.getenv("BASE_URL") or DEFAULT_BASE_URL


@pytest.fixture
def courier():
    base_url = get_base_url()
    login = f"test_courier_{uuid.uuid4().hex[:8]}"

    courier_data = {
        "login": login,
        "password": "1234",
        "firstName": "Test",
    }

    # Создаем курьера
    response = requests.post(f"{base_url}/api/v1/courier", json=courier_data)
    assert response.status_code == 201, (
        f"Курьер не создан: {response.status_code}, {response.text}"
    )

    # Авторизуемся
    login_response = requests.post(
        f"{base_url}/api/v1/courier/login",
        json={"login": courier_data["login"], "password": courier_data["password"]},
    )
    assert login_response.status_code == 200, (
        f"Авторизация не прошла: {login_response.status_code}, {login_response.text}"
    )
    courier_id = login_response.json()["id"]

    yield {
        "login": courier_data["login"],
        "password": courier_data["password"],
        "id": courier_id,
    }

    # Удаляем курьера (тестовый хендлер)
    requests.delete(f"{base_url}/api/v1/courier/{courier_id}")