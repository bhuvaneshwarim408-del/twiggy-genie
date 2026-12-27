import pytest
from sqlalchemy import select
from app import commerce
from app.auth import user_from_token
from app.db import Session
from app.models import Confirmation, Restaurant, User
from app.main import app
from app.seed import seed


@pytest.fixture
def db(monkeypatch):
    seed()
    monkeypatch.setattr(commerce, "is_open", lambda r: r.is_open)
    with Session() as s:
        yield s
        s.rollback()


def new_user(db, name):
    user = User(email=f"{name}{id(db)}@t.co", password_hash="x", diet="nonveg", allergens=[],
                city="Bengaluru", address="", lat=None, lng=None, budget=5000)
    db.add(user)
    db.commit()
    return user


def test_order_rules(db):
    a, b = new_user(db, "a"), new_user(db, "b")
    assert user_from_token(db, "bad") is None
    for bad in (lambda: commerce.menu(db, a, "R999"), lambda: commerce.set_item(db, a, "D9999")):
        with pytest.raises(commerce.Refused):
            bad()
    commerce.set_item(db, a, "D0001")
    old = commerce.preview(db, a).confirmation_id
    commerce.set_item(db, a, "D0001", 2)
    with pytest.raises(commerce.Refused):  # cart changed
        commerce.place(db, a, old)
    cid = commerce.preview(db, a).confirmation_id
    with pytest.raises(commerce.Refused):  # someone else's id
        commerce.place(db, b, cid)
    db.get(Confirmation, cid).expires_at = 0
    with pytest.raises(commerce.Refused):  # expired
        commerce.place(db, a, cid)
    cid = commerce.preview(db, a).confirmation_id
    order = commerce.place(db, a, cid)
    with pytest.raises(commerce.Refused):  # reused
        commerce.place(db, a, cid)
    with pytest.raises(commerce.Refused):  # other user's order
        commerce.track(db, b, order.order_id)
    closed = db.scalar(select(Restaurant).where(Restaurant.is_open.is_(False)))
    if closed:
        dish = commerce.menu(db, a, closed.id)[0]
        with pytest.raises(commerce.Refused):
            commerce.set_item(db, a, dish.id)
