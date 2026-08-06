def _register_and_token(client, email="priya@example.com"):
    res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "correcthorsebattery", "display_name": "Priya"},
    )
    return res.json()["access_token"]


def test_memory_starts_empty(client):
    token = _register_and_token(client)
    res = client.get("/api/v1/memory", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    body = res.json()
    assert body["standing_decisions"] == []
    assert body["learned"] == []


def test_ledger_starts_empty(client):
    token = _register_and_token(client)
    res = client.get("/api/v1/ledger", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    assert res.json()["items"] == []


def test_respond_to_nonexistent_offer_is_not_found(client):
    token = _register_and_token(client)
    res = client.post(
        "/api/v1/memory/standing-decisions",
        json={"offer_id": "does-not-exist", "accept": True},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 404


def test_revoke_nonexistent_standing_decision_is_not_found(client):
    token = _register_and_token(client)
    res = client.delete(
        "/api/v1/memory/standing-decisions/does-not-exist", headers={"Authorization": f"Bearer {token}"}
    )
    assert res.status_code == 404
