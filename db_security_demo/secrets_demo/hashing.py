"""Хранение PII: пароли хранятся хешированными с солью, а не открытым текстом."""
import bcrypt


def hash_password(plain_password: str) -> str:
    # XXX: bcrypt сам генерирует случайную соль и хранит её внутри хеша
    return bcrypt.hashpw(plain_password.encode(), bcrypt.gensalt()).decode()


def verify_password(plain_password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(plain_password.encode(), password_hash.encode())
