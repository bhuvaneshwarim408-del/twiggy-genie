from fastapi.testclient import TestClient
from app import commerce
from app.main import app


def test_group_order(monkeypatch):
    monkeypatch.setattr(commerce, "is_open", lambda r: True)
    client = TestClient(app)
    from app.seed import seed
    seed()
    token = client.post("/api/eval/token", json={"diet": "nonveg", "city": "Bengaluru"}).json()["token"]
    head = {"Authorization": f"Bearer {token}"}
    client.post("/api/cart/items", json={"dish_id": "D0001"}, headers=head)
    code = client.post("/api/group", headers=head).json()["code"]
    friend = {"name": "Asha", "dish_id": "D0001", "diet": "veg"}
    assert client.post(f"/api/group/{code}/items", json=friend).json()["cart"]["items"][0]["quantity"] == 2
    assert client.get("/api/group/wrong").status_code == 400


def test_food_search_and_favorites(monkeypatch):
    monkeypatch.setattr(commerce, "is_open", lambda r: True)
    client = TestClient(app)
    if True:
        token = client.post("/api/eval/token", json={"diet": "veg", "city": "Bengaluru"}).json()["token"]
        head = {"Authorization": f"Bearer {token}"}
        found = client.get("/api/food/search?q=paneer", headers=head).json()
        assert found and all("paneer" in d["name"].lower() and d["veg_type"] == "veg" for d in found)
        body = {"kind": "dish", "item_id": found[0]["id"]}
        assert len(client.post("/api/favorites", json=body, headers=head).json()) == 1
        assert client.post("/api/favorites", json=body, headers=head).json() == []
        assert client.get("/api/orders", headers=head).json() == []
        assert client.delete("/api/memory", headers=head).json() == {"ok": True}
