import os
import uuid

import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL")


@pytest.fixture
def courier():
    login = f"test_courier_{uuid.uuid4().hex[:8]}"
    courier_data = {
        "login": login,
        "password": "1234",
        "firstName": "Test",
    }

    # Создаем курьера
    response = requests.post(
        f"{BASE_URL}/api/v1/courier",
        json=courier_data,
    )
    assert response.status_code == 201, f"Курьер не создан: {response.text}"

    # Получаем id созданного курьера через авторизацию
    login_response = requests.post(
        f"{BASE_URL}/api/v1/courier/login",
        json={
            "login": courier_data["login"],
            "password": courier_data["password"],
        },
    )
    assert login_response.status_code == 200, f"Не удалось авторизоваться: {response.text}"
    courier_id = login_response.json()["id"]

    # Передаем в тест данные, необходимые для авторизации
    yield {
        "login": courier_data["login"],
        "password": courier_data["password"],
        "id": courier_id,
    }

    # После завершения теста удаляем созданного курьера
    delete_response = requests.delete(f"{BASE_URL}/api/v1/courier/{courier_id}")
    assert delete_response.status_code == 200, f"Курьер не удален: {delete_response.text}"