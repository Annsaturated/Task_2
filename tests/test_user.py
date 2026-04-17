import allure
import pytest
import requests
from data import AUTH_REGISTER, AUTH_LOGIN, AUTH_USER, generate_user, get_headers

@allure.feature("Пользователь")
class TestUser:

    @allure.story("Создание пользователя")
    @allure.title("Успешное создание пользователя")
    def test_create_unique_user(self):
        user = generate_user()
        response = requests.post(AUTH_REGISTER, json=user)
        assert response.status_code == 200
        resp_json = response.json()
        assert resp_json["success"] is True
        assert "accessToken" in resp_json
        assert "refreshToken" in resp_json
        assert resp_json["user"]["email"] == user["email"]
        assert resp_json["user"]["name"] == user["name"]

    @allure.story("Создание пользователя")
    @allure.title("Попытка создать уже зарегистрированного пользователя")
    def test_create_existing_user(self, new_user):
        # new_user уже зарегистрирован, пробуем зарегистрировать те же данные
        existing_data = {
            "email": new_user["email"],
            "password": new_user["password"],
            "name": new_user["name"]
        }
        response = requests.post(AUTH_REGISTER, json=existing_data)
        assert response.status_code == 403
        resp_json = response.json()
        assert resp_json["success"] is False
        assert resp_json["message"] == "User already exists"

    @pytest.mark.parametrize("missing_field", ["email", "password", "name"])
    @allure.story("Создание пользователя")
    @allure.title("Создание пользователя без обязательного поля")
    def test_create_user_missing_field(self, missing_field):
        user = generate_user()
        del user[missing_field]
        response = requests.post(AUTH_REGISTER, json=user)
        assert response.status_code == 403
        resp_json = response.json()
        assert resp_json["success"] is False
        assert resp_json["message"] == "Email, password and name are required fields"

    @allure.story("Логин пользователя")
    @allure.title("Успешный логин зарегистрированного пользователя")
    def test_login_existing_user(self, new_user):
        login_data = {
            "email": new_user["email"],
            "password": new_user["password"]
        }
        response = requests.post(AUTH_LOGIN, json=login_data)
        assert response.status_code == 200
        resp_json = response.json()
        assert resp_json["success"] is True
        assert "accessToken" in resp_json
        assert resp_json["user"]["email"] == new_user["email"]

    @pytest.mark.parametrize("wrong_email, wrong_password", [
        ("wrong@ex.com", "validpass123"),
        ("valid@ex.com", "wrongpass"),
        ("wrong@ex.com", "wrongpass")
    ])
    @allure.story("Логин пользователя")
    @allure.title("Логин с неверными данными")
    def test_login_invalid_credentials(self, new_user, wrong_email, wrong_password):
        # Используем email существующего пользователя для части тестов
        email = wrong_email if "wrong" in wrong_email else new_user["email"]
        password = wrong_password if "wrong" in wrong_password else new_user["password"]
        # Убедимся, что хотя бы одно поле неверное
        if email == new_user["email"] and password == new_user["password"]:
            password = "totally_wrong"
        login_data = {"email": email, "password": password}
        response = requests.post(AUTH_LOGIN, json=login_data)
        assert response.status_code == 401
        assert response.json()["success"] is False
        assert response.json()["message"] == "email or password are incorrect"

    @allure.story("Изменение данных пользователя")
    @allure.title("Изменение данных с авторизацией")
    def test_change_user_data_with_auth(self, new_user):
        new_name = "UpdatedName"
        new_email = generate_user()["email"]
        headers = get_headers(new_user["token"])
        payload = {"name": new_name, "email": new_email}
        response = requests.patch(AUTH_USER, json=payload, headers=headers)
        assert response.status_code == 200
        resp_json = response.json()
        assert resp_json["success"] is True
        assert resp_json["user"]["name"] == new_name
        assert resp_json["user"]["email"] == new_email

    @allure.story("Изменение данных пользователя")
    @allure.title("Изменение данных без авторизации (ожидается ошибка)")
    def test_change_user_data_without_auth(self, new_user):
        # Берём данные существующего пользователя, но не передаём токен
        new_name = "Hacker"
        payload = {"name": new_name}
        response = requests.patch(AUTH_USER, json=payload)
        assert response.status_code == 401
        resp_json = response.json()
        assert resp_json["success"] is False
        assert resp_json["message"] == "You should be authorised"