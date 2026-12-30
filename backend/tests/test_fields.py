def test_field_crud_cycle(client, auth_headers):
    r = client.post("/fields", json={"name": "North plot", "crop": "Wheat", "area": 2.5, "location": "Faisalabad"},
                     headers=auth_headers)
    assert r.status_code == 201
    field_id = r.json()["id"]

    r = client.get("/fields", headers=auth_headers)
    assert r.status_code == 200
    assert len(r.json()) == 1

    r = client.put(f"/fields/{field_id}",
                    json={"name": "North plot A", "crop": "Wheat", "area": 3.0, "location": "Faisalabad"},
                    headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["area"] == 3.0

    r = client.delete(f"/fields/{field_id}", headers=auth_headers)
    assert r.status_code == 204

    r = client.get("/fields", headers=auth_headers)
    assert r.json() == []


def test_update_missing_field_returns_404(client, auth_headers):
    r = client.put("/fields/000000000000000000000000",
                    json={"name": "X", "crop": "Y", "area": 1, "location": "Z"},
                    headers=auth_headers)
    assert r.status_code == 404
