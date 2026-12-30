def test_register_then_login(client):
    r = client.post("/auth/register", json={"email": "u@example.com", "password": "pass1234"})
    assert r.status_code == 201

    r = client.post("/auth/login", json={"email": "u@example.com", "password": "pass1234"})
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_duplicate_register_rejected(client):
    client.post("/auth/register", json={"email": "u@example.com", "password": "pass1234"})
    r = client.post("/auth/register", json={"email": "u@example.com", "password": "other123"})
    assert r.status_code == 400


def test_login_wrong_password_rejected(client):
    client.post("/auth/register", json={"email": "u@example.com", "password": "pass1234"})
    r = client.post("/auth/login", json={"email": "u@example.com", "password": "wrong"})
    assert r.status_code == 401


def test_protected_route_requires_token(client):
    r = client.get("/fields")
    assert r.status_code == 401
