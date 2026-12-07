"""Foundation tests: health, auth flow, and cross-user job isolation.

DATABASE_URL must be set before any app import so the engine binds to the
test database.
"""

import os
import uuid

os.environ["DATABASE_URL"] = "sqlite:///./test_foundation.db"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.database import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import ProcessingJob, User  # noqa: E402


@pytest.fixture(autouse=True)
def fresh_database():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def register(client: TestClient, email: str, password: str = "password123") -> dict:
    res = client.post("/api/auth/register", json={"email": email, "password": password})
    assert res.status_code == 201, res.text
    return res.json()


def login(client: TestClient, email: str, password: str = "password123") -> str:
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return res.json()["access_token"]


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def seed_job(user_id: int, type_: str = "analysis") -> str:
    db = SessionLocal()
    try:
        job = ProcessingJob(user_id=user_id, type=type_, status="succeeded", progress=100.0)
        db.add(job)
        db.commit()
        return job.id
    finally:
        db.close()


def test_health(client: TestClient):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"


def test_register_login_me(client: TestClient):
    user = register(client, "alice@example.com")
    assert user["email"] == "alice@example.com"
    assert "password_hash" not in user

    token = login(client, "alice@example.com")
    me = client.get("/api/auth/me", headers=auth(token))
    assert me.status_code == 200
    assert me.json()["email"] == "alice@example.com"


def test_duplicate_email_conflict(client: TestClient):
    register(client, "alice@example.com")
    res = client.post(
        "/api/auth/register",
        json={"email": "alice@example.com", "password": "password123"},
    )
    assert res.status_code == 409


def test_bad_credentials(client: TestClient):
    register(client, "alice@example.com")
    res = client.post(
        "/api/auth/login", json={"email": "alice@example.com", "password": "wrongpass1"}
    )
    assert res.status_code == 401


def test_jobs_require_auth(client: TestClient):
    assert client.get("/api/jobs").status_code == 401
    assert client.get(f"/api/jobs/{uuid.uuid4()}").status_code == 401


def test_job_isolation_between_users(client: TestClient):
    register(client, "alice@example.com")
    register(client, "bob@example.com")
    alice_token = login(client, "alice@example.com")
    bob_token = login(client, "bob@example.com")

    alice_db = SessionLocal()
    try:
        alice = alice_db.query(User).filter(User.email == "alice@example.com").one()
        job_id = str(uuid.uuid4())
        alice_db.add(
            ProcessingJob(
                id=job_id, user_id=alice.id, type="analysis", status="succeeded", progress=100.0
            )
        )
        alice_db.commit()
    finally:
        alice_db.close()

    # Owner can read the job.
    assert client.get(f"/api/jobs/{job_id}", headers=auth(alice_token)).status_code == 200

    # Another user gets 404 (never 403 / 200).
    res = client.get(f"/api/jobs/{job_id}", headers=auth(bob_token))
    assert res.status_code == 404

    # Lists are scoped to the caller.
    alice_list = client.get("/api/jobs", headers=auth(alice_token)).json()
    bob_list = client.get("/api/jobs", headers=auth(bob_token)).json()
    assert alice_list["total"] == 1
    assert bob_list["total"] == 0


def test_unknown_job_id_is_404_for_owner(client: TestClient):
    register(client, "alice@example.com")
    token = login(client, "alice@example.com")
    assert client.get(f"/api/jobs/{uuid.uuid4()}", headers=auth(token)).status_code == 404
