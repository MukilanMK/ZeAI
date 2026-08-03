def test_health_check(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_register_and_login(client):
    register_payload = {
        "full_name": "Test Farmer",
        "email": "test@example.com",
        "password": "TestPass123",
        "preferred_language": "en",
    }
    register_resp = client.post("/api/v1/auth/register", json=register_payload)
    assert register_resp.status_code == 201
    token = register_resp.json()["access_token"]
    assert token

    login_resp = client.post(
        "/api/v1/auth/login", json={"email": "test@example.com", "password": "TestPass123"}
    )
    assert login_resp.status_code == 200

    me_resp = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "test@example.com"
