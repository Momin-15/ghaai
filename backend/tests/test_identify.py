import io
import os

import pytest
import requests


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


def test_identify_rejects_oversized_photo(client, auth_headers, monkeypatch):
    from app.core.config import settings

    field_id = client.post(
        "/fields", json={"name": "F1", "crop": "Wheat", "area": 1, "location": "X"}, headers=auth_headers
    ).json()["id"]
    photo_id = client.post(
        f"/fields/{field_id}/photos", headers=auth_headers,
        files={"file": ("a.jpg", io.BytesIO(b"\xff\xd8\xff" + b"0" * 32), "image/jpeg")},
    ).json()["id"]

    # Simulate a photo that grew past the upload limit on disk (e.g. a
    # corrupted or tampered file) rather than re-uploading -- /identify
    # should still refuse it instead of shipping a huge payload to the AI API.
    monkeypatch.setattr(settings, "MAX_UPLOAD_BYTES", 10)

    r = client.post("/identify", json={"photo_id": photo_id}, headers=auth_headers)
    assert r.status_code == 400


def test_identify_falls_back_gracefully_on_provider_timeout(client, auth_headers, monkeypatch):
    from app.core.config import settings
    from app.services import ai_provider

    monkeypatch.setattr(settings, "GEMINI_API_KEY", "test-key")

    def fake_post(*args, **kwargs):
        raise requests.Timeout("the AI service took too long")

    monkeypatch.setattr(requests, "post", fake_post)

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
    assert body["weed_name"] == "Unknown weed"
    assert body["confidence"] == 0.0
