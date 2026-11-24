"""Пример логирования."""

SENSITIVE_FIELDS = {"password", "password_hash", "token", "api_key"}


def mask_email(email: str) -> str:
    if "@" not in email:
        return "***"
    name, domain = email.split("@", 1)
    visible = name[:1]
    return f"{visible}***@{domain}"


def safe_log_payload(payload: dict) -> dict:
    # XXX: То, что реально можно писать в лог вместо payload целиком
    masked = {}
    for key, value in payload.items():
        if key in SENSITIVE_FIELDS:
            masked[key] = "***"
        elif key == "email" and isinstance(value, str):
            masked[key] = mask_email(value)
        else:
            masked[key] = value
    return masked
