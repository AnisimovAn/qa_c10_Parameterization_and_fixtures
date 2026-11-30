import pytest
import requests

from conftest import BASE_URL


# Ожидаемые сообщения об ошибках — API возвращает их в поле "message"
MISSING_DATA_MESSAGE = "Недостаточно данных для входа"
NOT_FOUND_MESSAGE = "Учетная запись не найдена"


@pytest.mark.parametrize(
    "payload, expected_status, expected_message",
    [
        # 1. Успешная авторизация реальным курьером из фикстуры
        (
            {"login": "exist", "password": "right"},
            200,
            None,
        ),
        # 2. Верный логин, неверный пароль
        (
            {"login": "exist", "password": "wrong"},
            404,
            NOT_FOUND_MESSAGE,
        ),
        # 3. Запрос без логина
        (
            {"password": "1234"},
            400,
            MISSING_DATA_MESSAGE,
        ),
        # 4. Запрос без пароля
        (
            {"login": "exist"},
            400,
            MISSING_DATA_MESSAGE,
        ),
    ],
    ids=[
        "success",
        "wrong_password",
        "missing_login",
        "missing_password",
    ],
)
def test_courier_login(payload, expected_status, expected_message, courier):
    """Параметризованный тест авторизации курьера по четырём обязательным сценариям."""
    # Подставляем реальные данные курьера вместо заполнителей
    if payload.get("password") == "right":
        payload["password"] = courier["password"]
    if payload.get("login") == "exist":
        payload["login"] = courier["login"]

    response = requests.post(
        f"{BASE_URL}/api/v1/courier/login",
        json=payload,
    )

    # Проверяем статус-код
    assert response.status_code == expected_status

    # Проверяем тело ответа
    if expected_message is not None:
        assert response.json()["message"] == expected_message
    else:
        assert response.json()["id"] == courier["id"]