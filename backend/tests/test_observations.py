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
    assert len(r.json()) == 1
    assert r.json()[0]["weed_name"] == "Dhatura"


def test_filter_by_weed_name(client, auth_headers):
    field_id, photo_id = _make_field_and_photo(client, auth_headers)
    client.post("/observations", json={"photo_id": photo_id, "weed_name": "Dhatura", "severity": "high"},
                headers=auth_headers)

    r = client.get("/observations", params={"weed_name": "Dhatura"}, headers=auth_headers)
    assert len(r.json()) == 1

    r = client.get("/observations", params={"weed_name": "Nonexistent"}, headers=auth_headers)
    assert len(r.json()) == 0


def test_rejects_photo_from_another_user(client, auth_headers):
    client.post("/auth/register", json={"email": "other@example.com", "password": "pass1234"})
    other_token = client.post("/auth/login", json={"email": "other@example.com", "password": "pass1234"}).json()["access_token"]
    other_headers = {"Authorization": f"Bearer {other_token}"}

    _, photo_id = _make_field_and_photo(client, other_headers)

    r = client.post("/observations", json={"photo_id": photo_id, "weed_name": "Dhatura", "severity": "low"},
                     headers=auth_headers)
    assert r.status_code == 404
