from secrets_demo import hashing, log_masking


def test_hash_is_not_plaintext():
    h = hashing.hash_password("hunter2")
    assert h != "hunter2"
    assert h.startswith("$2b$")


def test_verify_correct_and_wrong_password():
    h = hashing.hash_password("hunter2")
    assert hashing.verify_password("hunter2", h) is True
    assert hashing.verify_password("wrong", h) is False


def test_mask_email():
    assert log_masking.mask_email("anna@example.com") == "a***@example.com"


def test_safe_log_payload_hides_password():
    payload = {"username": "anna", "password": "hunter2", "email": "anna@example.com"}
    masked = log_masking.safe_log_payload(payload)
    assert masked["password"] == "***"
    assert masked["email"] == "a***@example.com"
    assert masked["username"] == "anna"
