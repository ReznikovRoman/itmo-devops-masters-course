import mongomock
import pytest

from mongo_auth import auth


@pytest.fixture(autouse=True)
def patched_mongo(monkeypatch):
    client = mongomock.MongoClient()
    col = client["authdemo"]["users"]
    col.insert_many(
        [
            {"username": "admin", "password": "S3cr3t_Adm1n_2024!", "is_admin": True},
            {"username": "anna", "password": "anna2023", "is_admin": False},
        ]
    )
    monkeypatch.setattr(auth, "get_collection", lambda: col)


def test_normal_login_works():
    result = auth.login_vulnerable("anna", "anna2023")
    assert len(result) == 1
    assert result[0]["username"] == "anna"


def test_operator_injection_bypasses_password():
    result = auth.login_vulnerable("admin", {"$ne": None})
    assert len(result) == 1
    assert result[0]["username"] == "admin"


def test_safe_login_rejects_non_string_password():
    with pytest.raises(TypeError):
        auth.login_safe("admin", {"$ne": None})


def test_safe_login_still_works_normally():
    result = auth.login_safe("anna", "anna2023")
    assert len(result) == 1
