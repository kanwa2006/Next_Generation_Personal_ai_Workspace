def _register(client, email="priya@example.com", password="correcthorsebattery"):
    return client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "display_name": "Priya"},
    )


def test_register_returns_access_token_and_sets_refresh_cookie(client):
    res = _register(client)
    assert res.status_code == 201
    body = res.json()
    assert body["access_token"]
    assert "praxis_refresh" in res.cookies


def test_duplicate_email_is_rejected(client):
    _register(client)
    res = _register(client)
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "EMAIL_TAKEN"


def test_wrong_password_is_rejected_without_enumeration(client):
    _register(client)
    res = client.post(
        "/api/v1/auth/login", json={"email": "priya@example.com", "password": "wrong-password-123"}
    )
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "INVALID_CREDENTIALS"

    unknown = client.post(
        "/api/v1/auth/login", json={"email": "nobody@example.com", "password": "wrong-password-123"}
    )
    assert unknown.status_code == 401
    assert unknown.json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_me_requires_bearer_token(client):
    res = client.get("/api/v1/auth/me")
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "AUTH_ERROR"


def test_me_returns_workspace_label(client):
    reg = _register(client)
    token = reg.json()["access_token"]
    res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    assert res.json()["workspace"]["connector"] == "simulated"


def test_refresh_rotates_token_and_reuse_is_detected(client):
    _register(client)
    # Cookie is on the client jar after register; call refresh twice with the
    # first (now-stale) cookie to trigger reuse detection (ADR-004).
    old_cookie = client.cookies.get("praxis_refresh")
    first = client.post("/api/v1/auth/refresh")
    assert first.status_code == 200

    client.cookies.set("praxis_refresh", old_cookie)
    reused = client.post("/api/v1/auth/refresh")
    assert reused.status_code == 401
    assert reused.json()["error"]["code"] == "TOKEN_REUSE_DETECTED"


def test_cross_user_access_returns_404_not_403(client):
    # Documented in docs/07 §3 — confirming existence via 403 is itself a leak.
    reg = _register(client, email="a@example.com")
    token = reg.json()["access_token"]
    # No cross-user resource endpoints exist yet in Phase 1; this test is a
    # placeholder asserting the convention holds for /system/providers when
    # PRAXIS_DEBUG is unset (falls through to 404, not 403).
    res = client.get("/api/v1/system/providers", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 404
