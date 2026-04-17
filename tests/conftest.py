import pytest
import requests
from data import generate_user, AUTH_REGISTER, AUTH_USER, BASE_URL

@pytest.fixture
def new_user():
    #Создаёт пользователя, возвращает его данные и токен
    user = generate_user()
    response = requests.post(AUTH_REGISTER, json=user)
    assert response.status_code == 200, "Не удалось создать пользователя"
    response_json = response.json()
    token = response_json.get("accessToken")
    user_data = {
        "email": user["email"],
        "password": user["password"],
        "name": user["name"],
        "token": token
    }
    yield user_data

    # Удаление пользователя после теста
    if token:
        headers = {"Authorization": token}
        delete_response = requests.delete(AUTH_USER, headers=headers)
        assert delete_response.status_code in (200, 202, 204), \
            f"Не удалось удалить пользователя: {delete_response.status_code}"

@pytest.fixture
def auth_headers(new_user):
    #Заголовки с авторизацией для созданного пользователя
    return {"Authorization": new_user["token"]}

@pytest.fixture
def ingredient_list():
    #Возвращает список с одним валидным ингредиентом
    from data import VALID_INGREDIENT_HASH
    return [VALID_INGREDIENT_HASH]

@pytest.fixture(scope="session")
def valid_ingredient_hash():
    #Получает первый попавшийся хеш ингредиента из API
    response = requests.get(f"{BASE_URL}/ingredients")
    assert response.status_code == 200
    ingredients = response.json().get("data", [])
    assert len(ingredients) > 0, "Нет доступных ингредиентов"
    return ingredients[0]["_id"]