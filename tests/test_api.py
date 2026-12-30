
from fastapi.testclient import TestClient

from app.api import app
from app.auth import hash_password
from app.llm import OfflineLLM
import app.api as api_module
import app.auth as auth_module


client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"ok": True}


def test_chat_and_approve(monkeypatch):
    # Use the offline model so this test never consumes Groq API requests.
    # monkeypatch automatically restores the original graph after the test.
    monkeypatch.setattr(
        api_module,
        "graph",
        api_module.build_graph(llm=OfflineLLM()),
    )

    r = client.post(
        "/chat",
        json={
            "thread_id": "api1",
            "message": "send Asha: meeting at 5",
        },
    ).json()

    assert r["pending_action"]["name"] == "send_message"

    r = client.post(
        "/approve",
        json={
            "thread_id": "api1",
            "approve": True,
        },
    ).json()

    assert "(demo) message to Asha" in r["reply"]


def test_login_rejects_when_no_credentials_exist(monkeypatch, tmp_path):
    monkeypatch.setattr(auth_module, "USERS_DB", tmp_path / "users.db")
    monkeypatch.delenv("REVIEWASSIST_AUTH_EMAIL", raising=False)
    monkeypatch.delenv("REVIEWASSIST_AUTH_PASSWORD_HASH", raising=False)

    response = client.post(
        "/login",
        json={
            "email": "manager@example.com",
            "password": "test-password",
        },
    )

    assert response.status_code == 401
    assert "Invalid email or password" in response.json()["detail"]["error"]


def test_login_rejects_invalid_credentials(monkeypatch):
    monkeypatch.setenv("REVIEWASSIST_AUTH_EMAIL", "manager@example.com")
    monkeypatch.setenv(
        "REVIEWASSIST_AUTH_PASSWORD_HASH",
        hash_password("correct-password"),
    )

    response = client.post(
        "/login",
        json={
            "email": "manager@example.com",
            "password": "wrong-password",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"]["error"] == "Invalid email or password."


def test_login_accepts_configured_credentials(monkeypatch):
    monkeypatch.setenv("REVIEWASSIST_AUTH_EMAIL", "manager@example.com")
    monkeypatch.setenv(
        "REVIEWASSIST_AUTH_PASSWORD_HASH",
        hash_password("correct-password"),
    )

    response = client.post(
        "/login",
        json={
            "email": "manager@example.com",
            "password": "correct-password",
        },
    )

    assert response.status_code == 200
    assert response.json()["authenticated"] is True


def test_signup_and_login_registered_user(monkeypatch, tmp_path):
    monkeypatch.setattr(auth_module, "USERS_DB", tmp_path / "users.db")
    monkeypatch.delenv("REVIEWASSIST_AUTH_EMAIL", raising=False)
    monkeypatch.delenv("REVIEWASSIST_AUTH_PASSWORD_HASH", raising=False)

    signup = client.post(
        "/signup",
        json={
            "email": "new.owner@example.com",
            "password": "secure-password",
        },
    )

    assert signup.status_code == 200
    assert signup.json()["created"] is True

    login = client.post(
        "/login",
        json={
            "email": "new.owner@example.com",
            "password": "secure-password",
        },
    )

    assert login.status_code == 200
    assert login.json()["authenticated"] is True


def test_signup_rejects_duplicate_email(monkeypatch, tmp_path):
    monkeypatch.setattr(auth_module, "USERS_DB", tmp_path / "users.db")

    payload = {
        "email": "owner@example.com",
        "password": "secure-password",
    }

    first = client.post("/signup", json=payload)
    second = client.post("/signup", json=payload)

    assert first.status_code == 200
    assert second.status_code == 409
