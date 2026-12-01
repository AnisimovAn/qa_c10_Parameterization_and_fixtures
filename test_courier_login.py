import os
import time

import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL")

MISSING_DATA_MESSAGE = "Недостаточно данных для входа"
NOT_FOUND_MESSAGE = "Учетная запись не найдена"


def post_login(payload):
    """Отправляет POST /api/v1/courier/login.

    Повторяет запрос при сбоях стенда (ответы 5xx),
    не меняя ожидания теста.
    """
    response = None
    for _ in range(4):
        response = requests.post(
            f"{BASE_URL}/api/v1/courier/login",
            json=payload,
        )
        if response.status_code < 500:
            return response
        time.sleep(2)
    return response


class TestCourierLogin:
    @pytest.mark.parametrize(
        "login_type, password_type, expected_status, expected_message",
        [
            # Позитивный сценарий: реальные данные курьера из фикстуры
            ("valid", "valid", 200, None),
            # Негативные сценарии
            ("valid", "missing", 400, MISSING_DATA_MESSAGE),
            ("missing", "valid", 400, MISSING_DATA_MESSAGE),
            ("invalid", "valid", 404, NOT_FOUND_MESSAGE),
            ("valid", "invalid", 404, NOT_FOUND_MESSAGE),
        ],
        ids=[
            "success",
            "missing_password",
            "missing_login",
            "nonexistent_login",
            "wrong_password",
        ],
    )
    def test_courier_login(
        self,
        courier,
        login_type,
        password_type,
        expected_status,
        expected_message,
    ):
        # Подготовка login и password для каждого сценария
        if login_type == "valid":
            login = courier["login"]
        else:
            login = "nonexistent_user"

        if password_type == "valid":
            password = courier["password"]
        else:
            password = "wrong_password"

        payload = {}
        if login_type != "missing":
            payload["login"] = login
        if password_type != "missing":
            payload["password"] = password

        # Отправка POST /api/v1/courier/login
        response = post_login(payload)

        # Проверка ожидаемого статуса ответ
        assert response.status_code == expected_status, (
            f"Ожидался {expected_status}, получен {response.status_code}: {response.text}"
        )

        # Проверка тела ответа
        body = response.json()
        if expected_status == 200:
            assert "id" in body, f"В ответе нет поля id: {body}"
        else:
            assert body.get("message") == expected_message, (
                f"Ожидалось сообщение '{expected_message}', получено '{body.get('message')}'"
            )