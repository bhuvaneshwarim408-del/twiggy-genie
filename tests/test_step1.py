

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from app.db import Session
from app.main import app
from app.models import Dish, Restaurant


def test_step1():
    with TestClient(app) as client:
        with Session() as db:
            assert db.scalar(select(func.count()).select_from(Restaurant)) == 120
            assert db.scalar(select(func.count()).select_from(Dish)) == 3000

        profile = {"diet": "jain", "allergens": ["Peanut"], "city": "Pune", "budget": 500}
        token = client.post("/api/eval/token", json=profile).json()["token"]
        me = client.get("/api/me", headers={"Authorization": f"Bearer {token}"}).json()
        assert me["diet"] == "jain" and me["allergens"] == ["peanut"]
        assert client.get("/api/me").status_code == 401

        user = {**profile, "email": "a@b.com", "password": "Secret123!"}
        assert client.post("/api/signup", json=user).status_code == 200
        assert client.post("/api/signup", json=user).status_code == 409
        assert client.post("/api/login", json=user).status_code == 200
        bad = {**user, "password": "wrongpass1"}
        assert client.post("/api/login", json=bad).status_code == 401
