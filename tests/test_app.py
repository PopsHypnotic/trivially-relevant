from fastapi.testclient import TestClient
import main
client = TestClient(main.app)
def test_health():
    r = client.get("/health"); assert r.status_code == 200 and r.json()["ok"]
def test_discovery_shape():
    r = client.get("/get-discovery"); d = r.json()
    assert r.status_code == 200 and d["content"] and "type" in d
def test_tip_every_10():
    c = TestClient(main.app)
    seen = [c.get("/get-discovery").json() for _ in range(10)]
    assert seen[-1]["is_tip"] is True
    assert all(not s["is_tip"] for s in seen[:-1])
