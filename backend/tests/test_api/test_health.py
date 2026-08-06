def test_health_ok(client):
    res = client.get("/api/v1/system/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["provider"] == "degraded"  # no keys in the test environment


def test_providers_hidden_when_not_debug(client):
    res = client.get("/api/v1/system/providers")
    assert res.status_code == 401  # unauthenticated first
