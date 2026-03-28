"""
Tests for Item CRUD endpoints.
Covers: create, list, get, update, delete + validation edge cases.
"""

from datetime import date, timedelta


# ── Helpers ──────────────────────────────────────────────────────────────────

def create_item(client, auth_headers, geo_mock, overrides=None):
    payload = {
        "name": "Alice",
        "postcode": "90001",
        "title": "My Item",
        "users": ["Alice", "Bob"],
        "startDate": (date.today() + timedelta(weeks=2)).isoformat(),
    }
    if overrides:
        payload.update(overrides)
    return client.post("/items/", json=payload, headers=auth_headers)


# ── Create ────────────────────────────────────────────────────────────────────

def test_create_item_returns_201(client, auth_headers, geo_mock):
    res = create_item(client, auth_headers, geo_mock)
    assert res.status_code == 201
    data = res.json()
    assert data["name"] == "Alice"
    assert data["id"] is not None


def test_create_item_response_is_camel_case(client, auth_headers, geo_mock):
    """Response keys must be camelCase."""
    res = create_item(client, auth_headers, geo_mock)
    data = res.json()
    assert "directionFromNewYork" in data
    assert "startDate" in data
    # snake_case keys must NOT appear
    assert "direction_from_new_york" not in data
    assert "start_date" not in data


def test_create_item_geo_fields_populated(client, auth_headers, geo_mock):
    """Latitude, longitude, and direction should come from the geo service."""
    res = create_item(client, auth_headers, geo_mock)
    data = res.json()
    assert data["latitude"] == 34.05
    assert data["longitude"] == -118.24
    assert data["directionFromNewYork"] == "SW"


def test_create_item_name_not_in_users_fails(client, auth_headers, geo_mock):
    res = create_item(client, auth_headers, geo_mock, overrides={"name": "Charlie", "users": ["Alice"]})
    assert res.status_code == 422


def test_create_item_start_date_too_soon_fails(client, auth_headers, geo_mock):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    res = create_item(client, auth_headers, geo_mock, overrides={"startDate": tomorrow})
    assert res.status_code == 422


def test_create_item_invalid_postcode_fails(client, auth_headers, geo_mock):
    res = create_item(client, auth_headers, geo_mock, overrides={"postcode": "INVALID"})
    assert res.status_code == 422


def test_create_item_name_too_long_fails(client, auth_headers, geo_mock):
    long_name = "A" * 51
    res = create_item(client, auth_headers, geo_mock, overrides={"name": long_name, "users": [long_name]})
    assert res.status_code == 422


# ── List ──────────────────────────────────────────────────────────────────────

def test_list_items_returns_all(client, auth_headers, geo_mock):
    create_item(client, auth_headers, geo_mock)
    create_item(client, auth_headers, geo_mock)
    res = client.get("/items/", headers=auth_headers)
    assert res.status_code == 200
    assert len(res.json()) == 2


def test_list_items_empty(client, auth_headers):
    res = client.get("/items/", headers=auth_headers)
    assert res.status_code == 200
    assert res.json() == []


# ── Get ───────────────────────────────────────────────────────────────────────

def test_get_item_by_id(client, auth_headers, geo_mock):
    item_id = create_item(client, auth_headers, geo_mock).json()["id"]
    res = client.get(f"/items/{item_id}", headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["id"] == item_id


def test_get_item_not_found(client, auth_headers):
    res = client.get("/items/9999", headers=auth_headers)
    assert res.status_code == 404


# ── Update ────────────────────────────────────────────────────────────────────

def test_patch_item_updates_title(client, auth_headers, geo_mock):
    item_id = create_item(client, auth_headers, geo_mock).json()["id"]
    res = client.patch(f"/items/{item_id}", json={"title": "Updated"}, headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["title"] == "Updated"


def test_patch_item_name_not_in_users_fails(client, auth_headers, geo_mock):
    item_id = create_item(client, auth_headers, geo_mock).json()["id"]
    res = client.patch(
        f"/items/{item_id}",
        json={"name": "Charlie", "users": ["Alice", "Bob"]},
        headers=auth_headers,
    )
    assert res.status_code == 422


def test_patch_item_not_found(client, auth_headers):
    res = client.patch("/items/9999", json={"title": "X"}, headers=auth_headers)
    assert res.status_code == 404


# ── Delete ────────────────────────────────────────────────────────────────────

def test_delete_item(client, auth_headers, geo_mock):
    item_id = create_item(client, auth_headers, geo_mock).json()["id"]
    res = client.delete(f"/items/{item_id}", headers=auth_headers)
    assert res.status_code == 204
    # Confirm it's gone
    assert client.get(f"/items/{item_id}", headers=auth_headers).status_code == 404


def test_delete_item_not_found(client, auth_headers):
    res = client.delete("/items/9999", headers=auth_headers)
    assert res.status_code == 404
