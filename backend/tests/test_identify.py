import io


def test_identify_returns_weed_name_and_confidence(client, auth_headers):
    field_id = client.post(
        "/fields", json={"name": "F1", "crop": "Wheat", "area": 1, "location": "X"}, headers=auth_headers
    ).json()["id"]
    photo_id = client.post(
        f"/fields/{field_id}/photos", headers=auth_headers,
        files={"file": ("a.jpg", io.BytesIO(b"\xff\xd8\xff" + b"0" * 32), "image/jpeg")},
    ).json()["id"]

    r = client.post("/identify", json={"photo_id": photo_id}, headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["photo_id"] == photo_id
    assert "weed_name" in body
    assert 0.0 <= body["confidence"] <= 1.0


def test_identify_rejects_missing_photo(client, auth_headers):
    r = client.post("/identify", json={"photo_id": "000000000000000000000000"}, headers=auth_headers)
    assert r.status_code == 404
