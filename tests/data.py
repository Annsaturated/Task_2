from faker import Faker

fake = Faker()

BASE_URL = "https://stellarburgers.education-services.ru/api"

# Эндпоинты
AUTH_REGISTER = f"{BASE_URL}/auth/register"
AUTH_LOGIN = f"{BASE_URL}/auth/login"
AUTH_USER = f"{BASE_URL}/auth/user"
ORDERS = f"{BASE_URL}/orders"

# Валидный хеш ингредиента (из документации)
VALID_INGREDIENT_HASH = "61c0c5a71d1f82001bdaaa6d"  # например, флюоресцентная булка
# Неверный хеш
INVALID_INGREDIENT_HASH = "invalid_hash_123"

def generate_user():
    #Генерирует уникальные данные пользователя
    return {
        "email": fake.email(),
        "password": fake.password(length=8),
        "name": fake.first_name()
    }

def get_headers(token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = token
    return headers