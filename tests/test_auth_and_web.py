def test_web_ui_and_health(client):
    page = client.get("/")
    assert page.status_code == 200
    assert "Учёт успеваемости студентов" in page.text

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok", "environment": "test"}

    ver = client.get("/version")
    assert ver.status_code == 200
    assert "version" in ver.json() and "instance" in ver.json()


def test_auth_flow_and_unauthorized_rejection(client):
    unauth = client.post("/groups", json={"code": "241-372", "faculty": "ФИТ", "admission_year": 2024})
    assert unauth.status_code == 401

    me_no_token = client.get("/auth/me")
    assert me_no_token.status_code == 401

    reg = client.post(
        "/auth/register",
        json={"username": "dean_user", "password": "SecurePass2026!", "role": "admin"},
    )
    assert reg.status_code == 201

    dup = client.post(
        "/auth/register",
        json={"username": "dean_user", "password": "SecurePass2026!", "role": "admin"},
    )
    assert dup.status_code == 409

    bad_login = client.post("/auth/login", json={"username": "dean_user", "password": "WrongPassword"})
    assert bad_login.status_code == 401

    ok_login = client.post("/auth/login", json={"username": "dean_user", "password": "SecurePass2026!"})
    assert ok_login.status_code == 200
    token = ok_login.json()["access_token"]

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["username"] == "dean_user"

    bad_token = client.get("/auth/me", headers={"Authorization": "Bearer invalid.token"})
    assert bad_token.status_code == 401
