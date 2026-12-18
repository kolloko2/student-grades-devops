import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.config import get_settings
from app.database import Base, get_db, make_engine
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "test_grades.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path}")
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("MAX_GRADE_ATTEMPTS", "3")
    monkeypatch.setenv("AUTH_SECRET_KEY", "test-ephemeral-signing-value-for-pytest-only")
    get_settings.cache_clear()

    test_engine = make_engine(f"sqlite:///{db_path}")
    Base.metadata.create_all(bind=test_engine)
    TestingSession = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    test_engine.dispose()
    get_settings.cache_clear()


@pytest.fixture
def auth_headers(client):
    reg = client.post(
        "/auth/register",
        json={"username": "teacher_test", "password": "TestPassword123!", "role": "teacher"},
    )
    assert reg.status_code == 201
    login = client.post(
        "/auth/login",
        json={"username": "teacher_test", "password": "TestPassword123!"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
