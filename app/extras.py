"""Bonus features: group ordering and weather/time suggestions."""
import secrets
from datetime import datetime
from types import SimpleNamespace
from typing import Literal
import httpx
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from . import agent, commerce
from .auth import current_user
from .db import get_db
from .models import DisplayName, Dish, Favorite, Group, Order, Restaurant, User

router = APIRouter(prefix="/api")
CITIES = {"bengaluru": (12.97, 77.59), "mumbai": (19.07, 72.88), "delhi": (28.61, 77.21),
          "chennai": (13.08, 80.27), "hyderabad": (17.38, 78.49), "pune": (18.52, 73.86)}


class GroupItem(BaseModel):
    name: str = Field(min_length=1, max_length=30)
    dish_id: str
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: list[str] = []


def find_group(db, code):
    group = db.get(Group, code)
    if not group:
        raise commerce.Refused("Unknown group link")
    return group, db.get(User, group.host_id)


@router.post("/group")
def create_group(user: User = Depends(current_user), db: Session = Depends(get_db)):
    code = secrets.token_urlsafe(9)
    db.add(Group(code=code, host_id=user.id, log=[]))
    db.commit()
    return {"code": code}


@router.get("/group/{code}")
def view_group(code: str, db: Session = Depends(get_db)):
    """Friends see only the cart, its menu and who added what. Never the host's profile."""
    group, host = find_group(db, code)
    cart = commerce.view_cart(db, host)
    menu = commerce.menu(db, host, cart.restaurant_id) if cart.restaurant_id else []
    return {"cart": cart, "menu": menu, "log": group.log}


@router.post("/group/{code}/items")
def add_to_group(code: str, body: GroupItem, db: Session = Depends(get_db)):
    group, host = find_group(db, code)
    dish = db.get(Dish, body.dish_id)
    current = commerce.view_cart(db, host)
    if not dish or dish.restaurant_id != current.restaurant_id:
        raise commerce.Refused("Pick a dish from the group's restaurant")
    friend = SimpleNamespace(diet=body.diet, allergens=[a.lower() for a in body.allergens])
    if reason := commerce.unsafe_reason(friend, dish):
        raise commerce.Refused(reason)
    had = next((x.quantity for x in current.items if x.dish_id == dish.id), 0)
    commerce.set_item(db, host, dish.id, had + 1)  # also applies the host's rules
    group.log = [*group.log, f"{body.name} added {dish.name}"]
    db.commit()
    return view_group(code, db)


@router.get("/suggestions")
def suggestions(user: User = Depends(current_user), db: Session = Depends(get_db)):
    hour = datetime.now(commerce.IST).hour
    meal = "breakfast" if hour < 11 else "lunch" if hour < 16 else "snack" if hour < 19 else "dinner"
    words = {"breakfast": ["dosa", "idli", "paratha"], "lunch": ["biryani", "thali", "rice"],
             "snack": ["samosa", "chaat", "roll"], "dinner": ["paneer", "curry", "biryani"]}[meal]
    reason = f"It is {meal} time"
    temp = None
    try:
        lat, lng = CITIES[user.city.lower()]
        now = httpx.get("https://api.open-meteo.com/v1/forecast", timeout=4,
                        params={"latitude": lat, "longitude": lng, "current": "temperature_2m,rain"}
                        ).json()["current"]
        temp = round(now["temperature_2m"])
        if now["rain"] > 0:
            words, reason = ["pakora", "soup", "chai", *words], f"It is raining in {user.city}"
        elif now["temperature_2m"] > 32:
            words, reason = ["lassi", "juice", "ice cream", *words], f"It is hot in {user.city}"
    except (httpx.HTTPError, KeyError, ValueError):
        pass  # weather unavailable: use time of day only
    for word in words:
        if found := commerce.search(db, user, word, limit=3):
            return {"temp": temp, "reason": reason, "word": word, "restaurants": found, "city": user.city}
    return {"temp": temp, "reason": reason, "city": user.city, "word": "", "restaurants": commerce.search(db, user, limit=3)}


@router.get("/food/search")
def food_search(q: str = "", veg_only: bool = False, max_price: float | None = None,
                user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Dishes only, in the user's city, already filtered for diet and allergies."""
    term = f"%{q.strip()}%"
    query = (select(Dish, Restaurant).join(Restaurant, Dish.restaurant_id == Restaurant.id)
             .where(func.lower(Restaurant.city) == user.city.lower(), Dish.name.ilike(term))
             .order_by(Dish.rating.desc()))
    out = []
    for dish, place in db.execute(query):
        if (commerce.unsafe_reason(user, dish) or not commerce.is_open(place)
                or (veg_only and dish.veg_type != "veg") or (max_price and dish.price > max_price)):
            continue
        out.append({"id": dish.id, "name": dish.name, "price": dish.price, "rating": dish.rating,
                    "veg_type": dish.veg_type, "restaurant": place.name, "restaurant_id": place.id})
        if len(out) == 40:
            break
    return out


class Fav(BaseModel):
    kind: Literal["dish", "restaurant"]
    item_id: str


@router.get("/favorites")
def favorites(user: User = Depends(current_user), db: Session = Depends(get_db)):
    out = []
    for f in db.scalars(select(Favorite).where(Favorite.user_id == user.id)):
        item = db.get(Dish if f.kind == "dish" else Restaurant, f.item_id)
        out.append({"kind": f.kind, "item_id": f.item_id, "name": item.name})
    return out


@router.post("/favorites")
def toggle_favorite(body: Fav, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not db.get(Dish if body.kind == "dish" else Restaurant, body.item_id):
        raise commerce.Refused("Unknown item")
    old = db.get(Favorite, (user.id, body.kind, body.item_id))
    if old:
        db.delete(old)
    else:
        db.add(Favorite(user_id=user.id, **body.model_dump()))
    db.commit()
    return favorites(user, db)


@router.get("/orders")
def my_orders(user: User = Depends(current_user), db: Session = Depends(get_db)):
    out = []
    for o in db.scalars(select(Order).where(Order.user_id == user.id).order_by(Order.placed_at.desc())):
        names = [f"{qty} x {db.get(Dish, i).name}" for i, qty in o.items.items()]
        out.append({**commerce.track(db, user, o.id).model_dump(), "items": names})
    return out


@router.delete("/memory")
def clear_memory(user: User = Depends(current_user)):
    agent.SESSIONS.pop(user.id, None)
    return {"ok": True}


@router.get("/name")
def name(user: User = Depends(current_user), db: Session = Depends(get_db)):
    row = db.get(DisplayName, user.id)
    return {"name": row.name if row else ""}
