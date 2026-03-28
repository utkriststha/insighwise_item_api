"""Tests for authentication middleware."""


def test_missing_token_returns_403(client, valid_item_payload, geo_mock):
    """Requests without Authorization header should be rejected."""
    response = client.post("/items/", json=valid_item_payload)
    assert response.status_code == 403


def test_empty_bearer_token_returns_403(client, valid_item_payload, geo_mock):
    """Malformed Authorization header should be rejected."""
    response = client.post(
        "/items/",
        json=valid_item_payload,
        headers={"Authorization": "Bearer "},
    )
    # FastAPI's HTTPBearer rejects empty tokens with 403
    assert response.status_code in (401, 403)


def test_valid_token_allows_request(client, valid_item_payload, auth_headers, geo_mock):
    """Any non-empty bearer token should be accepted."""
    response = client.post("/items/", json=valid_item_payload, headers=auth_headers)
    assert response.status_code == 201
