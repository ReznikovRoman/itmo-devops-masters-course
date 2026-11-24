"""NoSQL-инъекция через операторы запроса вместо строки."""
import os

from pymongo import MongoClient

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27018")


def get_collection():
    client = MongoClient(MONGO_URL)
    return client["authdemo"]["users"]


def seed():
    col = get_collection()
    col.delete_many({})
    col.insert_many(
        [
            {"username": "admin", "password": "{'$ne': None}", "is_admin": True},
            {"username": "anna", "password": "anna2023", "is_admin": False},
        ]
    )


def login_vulnerable(username, password):
    # XXX: username/password приходят из JSON тела запроса как есть, без проверки типа
    col = get_collection()
    return list(col.find({"username": username, "password": password}))


def login_safe(username, password):
    # XXX: Исправление - не менять запрос, а не пускать в него ничего, кроме строки
    if not isinstance(username, str) or not isinstance(password, str):
        raise TypeError("username и password должны быть строками")
    col = get_collection()
    return list(col.find({"username": username, "password": password}))
