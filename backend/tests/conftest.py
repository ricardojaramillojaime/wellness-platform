"""Tests run against a throwaway PostgreSQL database built with the real migrations."""

import os

import psycopg2
import pytest
from psycopg2 import sql

TEST_DB = "wellness_test"
ADMIN_URL = os.getenv("TEST_ADMIN_URL", "postgresql://postgres:postgres@localhost:5432/postgres")
TEST_URL = ADMIN_URL.rsplit("/", 1)[0] + f"/{TEST_DB}"

# Must be set before the app is imported.
os.environ["DATABASE_URL"] = TEST_URL
os.environ["SECRET_KEY"] = "test-secret-key-test-secret-key-0123456789"


def _recreate_database() -> None:
    conn = psycopg2.connect(ADMIN_URL)
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute(sql.SQL("DROP DATABASE IF EXISTS {}").format(sql.Identifier(TEST_DB)))
        cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(TEST_DB)))
    conn.close()


@pytest.fixture(scope="session", autouse=True)
def _database():
    _recreate_database()
    from alembic import command
    from alembic.config import Config

    cfg = Config(os.path.join(os.path.dirname(__file__), "..", "alembic.ini"))
    cfg.set_main_option("script_location", os.path.join(os.path.dirname(__file__), "..", "alembic"))
    command.upgrade(cfg, "head")
    yield


@pytest.fixture(autouse=True)
def _clean_tables():
    yield
    conn = psycopg2.connect(TEST_URL)
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute(
            "TRUNCATE gamification, alerts, active_breaks, daily_questionnaires, pulse_surveys, shifts, "
            "audit_logs, consents, users CASCADE"
        )
    conn.close()


@pytest.fixture()
def client():
    from fastapi.testclient import TestClient

    from app.main import app

    return TestClient(app)


@pytest.fixture()
def make_user(client):
    """Register a collaborator and return (headers, user_json)."""

    def _make(email="ana@example.com", password="password123", consent=True):
        r = client.post(
            "/api/auth/register",
            json={"email": email, "password": password, "full_name": "Ana Test"},
        )
        assert r.status_code == 201, r.text
        login = client.post("/api/auth/login", data={"username": email, "password": password})
        assert login.status_code == 200, login.text
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        if consent:
            assert client.post("/api/privacy/consent", json={"granted": True}, headers=headers).status_code == 200
        return headers, r.json()

    return _make


@pytest.fixture()
def headers_for_role(client, make_user):
    """Return a function that creates a user with the given role and its auth headers."""
    from app.database import SessionLocal
    from app.models import User

    def _make(role):
        email = f"{role}@example.com"
        make_user(email)
        db = SessionLocal()
        db.query(User).filter(User.email == email).update({"role": role})
        db.commit()
        db.close()
        login = client.post("/api/auth/login", data={"username": email, "password": "password123"})
        return {"Authorization": f"Bearer {login.json()['access_token']}"}

    return _make


@pytest.fixture()
def admin_headers(headers_for_role):
    return headers_for_role("admin")


@pytest.fixture()
def coordinator_headers(headers_for_role):
    return headers_for_role("coordinador")
