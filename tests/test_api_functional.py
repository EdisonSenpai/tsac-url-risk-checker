import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Setam baza de date de test inainte sa importam aplicatia.
os.environ["DB_PATH"] = "test_app.db"

from app.database import init_db
from app.main import app


TEST_DB_PATH = Path("test_app.db")


@pytest.fixture(autouse=True)
def reset_test_database():
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()

    init_db()

    yield

    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()


@pytest.fixture
def client():
    return TestClient(app)


def register_user(client, email="user@test.com", password="User123!", role="user"):
    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": password,
            "role": role,
        },
    )
    return response


def login_user(client, email="user@test.com", password="User123!"):
    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )
    return response


def get_auth_headers(token):
    return {
        "Authorization": f"Bearer {token}"
    }


class TestHealthEndpoint:
    def test_health_endpoint_returns_ok(self, client):
        response = client.get("/health")

        assert response.status_code == 200
        assert response.json()["status"] == "ok"
        assert response.json()["service"] == "tsac-url-auth-project"


class TestRegisterEndpoint:
    def test_register_valid_user_returns_200(self, client):
        response = register_user(client)

        assert response.status_code == 200

        data = response.json()
        assert data["email"] == "user@test.com"
        assert data["role"] == "user"
        assert "id" in data

    def test_register_invalid_email_returns_400(self, client):
        response = register_user(client, email="invalid-email")

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid email format"

    def test_register_weak_password_returns_400(self, client):
        response = register_user(client, password="weak")

        assert response.status_code == 400
        assert response.json()["detail"] == "Password is too weak"

    def test_public_register_always_creates_normal_user(self, client):
        response = register_user(client, role="admin")

        assert response.status_code == 200
        assert response.json()["role"] == "user"

    def test_admin_can_create_admin_user(self, client):
        login_response = login_user(
            client,
            email="admin@tsac.local",
            password="Admin123!",
        )

        token = login_response.json()["access_token"]

        response = client.post(
            "/admin/users",
            json={
                "email": "second.admin@test.com",
                "password": "Admin123!",
                "role": "admin",
            },
            headers=get_auth_headers(token),
        )

        assert response.status_code == 200
        assert response.json()["email"] == "second.admin@test.com"
        assert response.json()["role"] == "admin"

    def test_register_duplicate_user_returns_409(self, client):
        first_response = register_user(client)
        second_response = register_user(client)

        assert first_response.status_code == 200
        assert second_response.status_code == 409
        assert second_response.json()["detail"] == "User already exists"


class TestLoginEndpoint:
    def test_login_valid_user_returns_token(self, client):
        register_user(client)

        response = login_user(client)

        assert response.status_code == 200

        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_with_wrong_password_returns_401(self, client):
        register_user(client)

        response = login_user(client, password="Wrong123!")

        assert response.status_code == 401
        assert response.json()["detail"] == "Invalid email or password"

    def test_login_with_unknown_email_returns_401(self, client):
        response = login_user(client, email="unknown@test.com")

        assert response.status_code == 401
        assert response.json()["detail"] == "Invalid email or password"


class TestUserProfileEndpoint:
    def test_users_me_with_valid_token_returns_profile(self, client):
        register_user(client)
        login_response = login_user(client)
        token = login_response.json()["access_token"]

        response = client.get(
            "/users/me",
            headers=get_auth_headers(token),
        )

        assert response.status_code == 200

        data = response.json()
        assert data["email"] == "user@test.com"
        assert data["role"] == "user"

    def test_users_me_without_token_returns_401(self, client):
        response = client.get("/users/me")

        assert response.status_code == 401


class TestAdminUsersEndpoint:
    def test_admin_users_with_admin_token_returns_users(self, client):
        register_user(client, email="user@test.com", password="User123!", role="user")

        login_response = login_user(
            client,
            email="admin@tsac.local",
            password="Admin123!",
        )
        token = login_response.json()["access_token"]

        response = client.get(
            "/admin/users",
            headers=get_auth_headers(token),
        )

        assert response.status_code == 200

        data = response.json()
        emails = [user["email"] for user in data]

        assert "admin@tsac.local" in emails
        assert "user@test.com" in emails

    def test_admin_users_with_normal_user_returns_403(self, client):
        register_user(client)
        login_response = login_user(client)
        token = login_response.json()["access_token"]

        response = client.get(
            "/admin/users",
            headers=get_auth_headers(token),
        )

        assert response.status_code == 403
        assert response.json()["detail"] == "Admin access required"


class TestUrlCheckEndpoint:
    def test_url_check_with_valid_token_returns_safe_result(self, client):
        register_user(client)
        login_response = login_user(client)
        token = login_response.json()["access_token"]

        response = client.post(
            "/url/check",
            json={
                "url": "https://google.com"
            },
            headers=get_auth_headers(token),
        )

        assert response.status_code == 200

        data = response.json()
        assert data["url"] == "https://google.com"
        assert data["classification"] == "SAFE"
        assert data["score"] <= 20

    def test_url_check_dangerous_url_returns_dangerous_result(self, client):
        register_user(client)
        login_response = login_user(client)
        token = login_response.json()["access_token"]

        response = client.post(
            "/url/check",
            json={
                "url": "http://192.168.1.10/login/verify-password"
            },
            headers=get_auth_headers(token),
        )

        assert response.status_code == 200

        data = response.json()
        assert data["classification"] == "DANGEROUS"
        assert data["score"] > 50
        assert len(data["reasons"]) >= 2

    def test_url_check_without_token_returns_401(self, client):
        response = client.post(
            "/url/check",
            json={
                "url": "https://google.com"
            },
        )

        assert response.status_code == 401


class TestUrlHistoryEndpoint:
    def test_url_history_returns_only_current_user_checks(self, client):
        register_user(client, email="user1@test.com", password="User123!", role="user")
        register_user(client, email="user2@test.com", password="User123!", role="user")

        user1_login = login_user(client, email="user1@test.com", password="User123!")
        user2_login = login_user(client, email="user2@test.com", password="User123!")

        user1_token = user1_login.json()["access_token"]
        user2_token = user2_login.json()["access_token"]

        client.post(
            "/url/check",
            json={"url": "https://google.com"},
            headers=get_auth_headers(user1_token),
        )

        client.post(
            "/url/check",
            json={"url": "http://192.168.1.10/login"},
            headers=get_auth_headers(user2_token),
        )

        response = client.get(
            "/url/history",
            headers=get_auth_headers(user1_token),
        )

        assert response.status_code == 200

        data = response.json()
        assert len(data) == 1
        assert data[0]["url"] == "https://google.com"

    def test_url_history_without_token_returns_401(self, client):
        response = client.get("/url/history")

        assert response.status_code == 401


class TestAdminUrlChecksEndpoint:
    def test_admin_url_checks_returns_all_checks(self, client):
        register_user(client, email="user@test.com", password="User123!", role="user")

        admin_login = login_user(
            client,
            email="admin@tsac.local",
            password="Admin123!",
        )
        user_login = login_user(client, email="user@test.com", password="User123!")

        admin_token = admin_login.json()["access_token"]
        user_token = user_login.json()["access_token"]

        client.post(
            "/url/check",
            json={"url": "google.com"},
            headers=get_auth_headers(user_token),
        )

        response = client.get(
            "/admin/url-checks",
            headers=get_auth_headers(admin_token),
        )

        assert response.status_code == 200

        data = response.json()
        assert len(data) >= 1
        assert data[0]["user_email"] == "user@test.com"
        assert data[0]["url"] == "https://google.com"

    def test_admin_url_checks_with_normal_user_returns_403(self, client):
        register_user(client)
        login_response = login_user(client)
        token = login_response.json()["access_token"]

        response = client.get(
            "/admin/url-checks",
            headers=get_auth_headers(token),
        )

        assert response.status_code == 403
        assert response.json()["detail"] == "Admin access required"