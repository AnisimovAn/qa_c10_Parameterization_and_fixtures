import os
import uuid

import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL")


@pytest.fixture
def courier():
    # Генерируем уникальный логин, чтобы тесты не зависели от существующих данных
    login = f"test_courier_{uuid.uuid4().hex[:8]}"

    courier_data = {
        "login": login,
        "password": "1234",
        "firstName": "Test",
    }

    # Создаём курьера через API
    response = requests.post(
        f"{BASE_URL}/api/v1/courier",
        json=courier_data,
    )
    assert response.status_code == 201, (
        f"Курьер не создан: {response.status_code}, {response.text}"
    )

    # Авторизуемся и получаем id созданного курьера
    login_response = requests.post(
        f"{BASE_URL}/api/v1/courier/login",
        json={"login": courier_data["login"], "password": courier_data["password"]},
    )
    assert login_response.status_code == 200, (
        f"Авторизация не прошла: {login_response.status_code}, {login_response.text}"
    )
    courier_id = login_response.json()["id"]

    # Передаём тесту данные для авторизации
    yield {
        "login": courier_data["login"],
        "password": courier_data["password"],
        "id": courier_id,
    }

    # Удаляем курьера после завершения теста
    requests.delete(f"{BASE_URL}/api/v1/courier/{courier_id}")