import allure
import pytest
import requests
from data import ORDERS,INVALID_INGREDIENT_HASH

@allure.feature("Заказы")
class TestOrder:

    @allure.story("Создание заказа")
    @allure.title("Создание заказа с авторизацией и валидными ингредиентами")
    def test_create_order_with_auth(self, new_user, ingredient_list):
        headers = {"Authorization": new_user["token"]}
        payload = {"ingredients": ingredient_list}
        response = requests.post(ORDERS, json=payload, headers=headers)
        assert response.status_code == 200
        resp_json = response.json()
        assert resp_json["success"] is True
        assert "order" in resp_json
        assert "number" in resp_json["order"]

    @allure.story("Создание заказа")
    @allure.title("Создание заказа без авторизации и с валидными ингредиентами")
    def test_create_order_without_auth(self, ingredient_list):
        payload = {"ingredients": ingredient_list}
        response = requests.post(ORDERS, json=payload)
        assert response.status_code == 200
        resp_json = response.json()
        assert resp_json["success"] is True
        assert "order" in resp_json

    @allure.story("Создание заказа")
    @allure.title("Создание заказа без ингредиентов")
    def test_create_order_no_ingredients(self, new_user):
        headers = {"Authorization": new_user["token"]}
        payload = {"ingredients": []}
        response = requests.post(ORDERS, json=payload, headers=headers)
        assert response.status_code == 400
        resp_json = response.json()
        assert resp_json["success"] is False
        assert resp_json["message"] == "Ingredient ids must be provided"

    @allure.story("Создание заказа")
    @allure.title("Создание заказа с неверным хешем ингредиента")
    def test_create_order_invalid_ingredient_hash(self, new_user):
        headers = {"Authorization": new_user["token"]}
        payload = {"ingredients": [INVALID_INGREDIENT_HASH]}
        response = requests.post(ORDERS, json=payload, headers=headers)
        assert response.status_code == 500
      
    @allure.story("Получение заказов пользователя")
    @allure.title("Авторизованный пользователь получает заказы")
    def test_get_user_orders_with_auth(self, new_user, ingredient_list):
        # Сначала создадим хотя бы один заказ
        headers = {"Authorization": new_user["token"]}
        create_payload = {"ingredients": ingredient_list}
        requests.post(ORDERS, json=create_payload, headers=headers)

        response = requests.get(ORDERS, headers=headers)
        assert response.status_code == 200
        resp_json = response.json()
        assert resp_json["success"] is True
        assert "orders" in resp_json
        assert isinstance(resp_json["orders"], list)
        # Можно проверить, что заказ появился
        assert len(resp_json["orders"]) >= 1

    @allure.story("Получение заказов пользователя")
    @allure.title("Неавторизованный пользователь не может получить заказы")
    def test_get_user_orders_without_auth(self):
        response = requests.get(ORDERS)
        assert response.status_code == 401
        resp_json = response.json()
        assert resp_json["success"] is False
        assert resp_json["message"] == "You should be authorised"