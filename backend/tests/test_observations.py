import io


def _make_field_and_photo(client, headers):
    field_id = client.post(
        "/fields", json={"name": "F1", "crop": "Wheat", "area": 1, "location": "X"}, headers=headers
    ).json()["id"]
    photo_id = client.post(
        f"/fields/{field_id}/photos", headers=headers,
        files={"file": ("a.jpg", io.BytesIO(b"\xff\xd8\xff" + b"0" * 32), "image/jpeg")},
    ).json()["id"]
    return field_id, photo_id


def test_create_and_list_observation(client, auth_headers):
    field_id, photo_id = _make_field_and_photo(client, auth_headers)

    r = client.post("/observations", json={"photo_id": photo_id, "weed_name": "Dhatura", "severity": "high"},
                     headers=auth_headers)
    assert r.status_code == 201

    r = client.get("/observations", headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert len(body["items"]) == 1
    assert body["items"][0]["weed_name"] == "Dhatura"


def test_filter_by_weed_name(client, auth_headers):
    field_id, photo_id = _make_field_and_photo(client, auth_headers)
    client.post("/observations", json={"photo_id": photo_id, "weed_name": "Dhatura", "severity": "high"},
                headers=auth_headers)

    r = client.get("/observations", params={"weed_name": "Dhatura"}, headers=auth_headers)
    assert len(r.json()["items"]) == 1

    r = client.get("/observations", params={"weed_name": "Nonexistent"}, headers=auth_headers)
    assert len(r.json()["items"]) == 0


def test_pagination_fixed_page_size_and_has_next(client, auth_headers, monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "OBSERVATIONS_PAGE_SIZE", 2)
    field_id, photo_id = _make_field_and_photo(client, auth_headers)
    for name in ["Dhatura", "Phalaris minor", "Chenopodium album"]:
        client.post("/observations", json={"photo_id": photo_id, "weed_name": name, "severity": "low"},
                     headers=auth_headers)

    r = client.get("/observations", params={"page": 1}, headers=auth_headers)
    body = r.json()
    assert len(body["items"]) == 2
    assert body["has_next"] is True

    r = client.get("/observations", params={"page": 2}, headers=auth_headers)
    body = r.json()
    assert len(body["items"]) == 1
    assert body["has_next"] is False


def test_pagination_stays_responsive_with_many_records(client, auth_headers):
    field_id, photo_id = _make_field_and_photo(client, auth_headers)
    for i in range(500):
        client.post("/observations", json={"photo_id": photo_id, "weed_name": f"Weed {i}", "severity": "low"},
                     headers=auth_headers)

    r = client.get("/observations", params={"page": 1}, headers=auth_headers)
    body = r.json()
    assert r.status_code == 200
    assert len(body["items"]) == body["page_size"]
    assert body["has_next"] is True


def test_rejects_photo_from_another_user(client, auth_headers):
    client.post("/auth/register", json={"email": "other@example.com", "password": "pass1234"})
    other_token = client.post("/auth/login", json={"email": "other@example.com", "password": "pass1234"}).json()["access_token"]
    other_headers = {"Authorization": f"Bearer {other_token}"}

    _, photo_id = _make_field_and_photo(client, other_headers)

    r = client.post("/observations", json={"photo_id": photo_id, "weed_name": "Dhatura", "severity": "low"},
                     headers=auth_headers)
    assert r.status_code == 404
