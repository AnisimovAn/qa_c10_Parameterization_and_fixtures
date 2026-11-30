import pytest
import requests

from conftest import BASE_URL

# Ожидаемые сообщения об ошибках — API возвращает их в поле "message"
MISSING_DATA_MESSAGE = "Недостаточно данных для входа"
NOT_FOUND_MESSAGE = "Учетная запись не найдена"


@pytest.mark.parametrize(
    "payload, expected_status, expected_message",
    [
        # Позитивный кейс: реальные данные курьера из фикстуры
        (
            {"login": "exist", "password": "right"},
            200,
            None,
        ),
        # Неверный пароль у существующего пользователя
        (
            {"login": "exist", "password": "wrong"},
            404,
            NOT_FOUND_MESSAGE,
        ),
        # Несуществующий пользователь
        (
            {"login": "nobody_here", "password": "1234"},
            404,
            NOT_FOUND_MESSAGE,
        ),
        # Негативные кейсы с неполными данными
        (
            {"password": "1234"},
            400,
            MISSING_DATA_MESSAGE,
        ),
        (
            {"login": "exist"},
            400,
            MISSING_DATA_MESSAGE,
        ),
        (
            {},
            400,
            MISSING_DATA_MESSAGE,
        ),
    ],
    ids=[
        "success",
        "wrong_password",
        "nonexistent_user",
        "missing_login",
        "missing_password",
        "empty_payload",
    ],
)
def test_courier_login(payload, expected_status, expected_message, courier):
    """Параметризованный тест авторизации курьера.

    Позитивный кейс использует данные реального курьера из фикстуры,
    в негативных кейсах вместо них подставляются заведомо неверные значения.
    """
    # Подставляем реальные данные вместо заполнителей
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
        # При ошибке — текст сообщения
        assert response.json()["message"] == expected_message
    else:
        # При успехе — в ответе есть id нашего курьера
        assert response.json()["id"] == courier["id"]