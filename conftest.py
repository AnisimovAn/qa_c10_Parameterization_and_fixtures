import os
import uuid

import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL")


@pytest.fixture
def courier():
    # Уникальный логин, чтобы тесты не конфликтовали между запусками
    login = f"test_courier_{uuid.uuid4().hex[:8]}"

    courier_data = {
        "login": login,
        "password": "1234",
        "firstName": "Test",
    }

    # Создаём курьера и сразу проверяем, что создание прошло успешно
    response = requests.post(
        f"{BASE_URL}/api/v1/courier",
        json=courier_data,
    )
    assert response.status_code == 201, (
        f"Курьер не создан: {response.status_code}, {response.text}"
    )

    # Получаем id созданного курьера через авторизацию
    login_response = requests.post(
        f"{BASE_URL}/api/v1/courier/login",
        json={"login": courier_data["login"], "password": courier_data["password"]},
    )
    assert login_response.status_code == 200, (
        f"Не удалось авторизоваться: {login_response.status_code}, {login_response.text}"
    )
    courier_id = login_response.json()["id"]

    # Отдаём тесту данные, необходимые для авторизации
    yield {
        "login": courier_data["login"],
        "password": courier_data["password"],
        "id": courier_id,
    }

    # После завершения теста удаляем созданного курьера
    delete_response = requests.delete(f"{BASE_URL}/api/v1/courier/{courier_id}")
    assert delete_response.status_code == 200, (
        f"Курьер не удалён: {delete_response.status_code}, {delete_response.text}"
    )
