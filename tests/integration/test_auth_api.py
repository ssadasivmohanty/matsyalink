"""MatsyaLink — Integration Tests: Auth API Endpoints"""

import pytest


def test_health_check(client):
    res = client.get("/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "ok"


def test_me_without_token(client):
    res = client.get("/api/v1/auth/me")
    assert res.status_code == 401


def test_me_with_valid_token(client, auth_headers):
    res = client.get("/api/v1/auth/me", headers=auth_headers)
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert "data" in data


def test_update_profile(client, auth_headers):
    res = client.put(
        "/api/v1/auth/me",
        json={"full_name": "Updated Name", "language": "hi"},
        headers=auth_headers,
    )
    assert res.status_code == 200
    assert res.get_json()["data"]["full_name"] == "Updated Name"


def test_send_otp_invalid_mobile(client):
    res = client.post("/api/v1/auth/send-otp", json={"mobile": "9876543210"})
    assert res.status_code == 422


def test_send_otp_valid_mobile(client):
    res = client.post("/api/v1/auth/send-otp", json={"mobile": "+919876543210"})
    # In test env, MSG91 is mocked — should still return 200
    assert res.status_code == 200
