import json
import logging

from sqlalchemy.exc import OperationalError

from app.database import get_db
from app.main import app


def test_metrics_and_request_id(client, auth_headers):
    resp = client.get("/groups")
    assert resp.status_code == 200
    assert "X-Request-ID" in resp.headers

    metrics = client.get("/metrics")
    assert metrics.status_code == 200
    assert "grades_database_up 1.0" in metrics.text
    assert "grades_academic_debts" in metrics.text
    assert "grades_requests_total" in metrics.text


def test_database_failure_reports_503_and_metric_zero(client):
    class BrokenSession:
        def execute(self, *args, **kwargs):
            raise OperationalError("SELECT 1", {}, Exception("db down"))

        def scalar(self, *args, **kwargs):
            raise OperationalError("SELECT", {}, Exception("db down"))

        def rollback(self):
            pass

    def override_broken():
        yield BrokenSession()

    previous = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_broken
    try:
        health = client.get("/health")
        assert health.status_code == 503
        metrics = client.get("/metrics")
        assert metrics.status_code == 200
        assert "grades_database_up 0.0" in metrics.text
    finally:
        if previous is not None:
            app.dependency_overrides[get_db] = previous


def test_logs_never_expose_secrets(client, caplog):
    secret_password = "UltraSecretPassword98765!"
    logger = logging.getLogger("grades.requests")
    records = []

    class CaptureHandler(logging.Handler):
        def emit(self, record):
            records.append(record.getMessage())

    handler = CaptureHandler()
    logger.addHandler(handler)
    try:
        reg = client.post(
            "/auth/register",
            json={"username": "secret_tester", "password": secret_password, "role": "teacher"},
        )
        assert reg.status_code == 201
        login = client.post(
            "/auth/login",
            json={"username": "secret_tester", "password": secret_password},
        )
        assert login.status_code == 200
        token = login.json()["access_token"]
        me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert me.status_code == 200
    finally:
        logger.removeHandler(handler)

    assert len(records) >= 3
    for raw in records:
        parsed = json.loads(raw)
        assert "request_id" in parsed
        assert secret_password not in raw
        assert token not in raw
