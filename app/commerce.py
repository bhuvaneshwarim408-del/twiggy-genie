"""All business rules live here, so REST, MCP and the agent cannot bypass them."""
import math
import secrets
import time
from datetime import datetime, timedelta, timezone
from sqlalchemy import func, select, update
from .models import Cart, Confirmation, Dish, Order, Restaurant
from .schemas import CartOut, DishOut, Line, OrderOut, PreviewOut, RestaurantOut

IST = timezone(timedelta(hours=5, minutes=30))
STATUSES = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"]
STEP_SECONDS = 30  # simulator speed
ALIASES = {"nuts": {"peanut", "tree_nut"}, "nut": {"peanut", "tree_nut"}, "peanuts": {"peanut"},
           "tree nuts": {"tree_nut"}, "milk": {"dairy"}, "lactose": {"dairy"}, "wheat": {"gluten"},
           "eggs": {"egg"}, "soya": {"soy"}, "prawn": {"shellfish"}}


class Refused(ValueError):
    """A rule blocked the request."""


def is_open(r: Restaurant) -> bool:
    now = datetime.now(IST).strftime("%H:%M")
    start, end = r.open_hours.split("-")
    inside = start <= now < end if start < end else now >= start or now < end
    return r.is_open and inside


def unsafe_reason(user, d: Dish) -> str | None:
    blocked = set()
    for a in user.allergens:
        blocked |= ALIASES.get(a, {a.replace(" ", "_")})
    if hit := blocked & set(d.allergens):
        return f"{d.name} contains {', '.join(sorted(hit))}"
    allowed = {"veg": {"veg"}, "jain": {"veg"}, "eggetarian": {"veg", "egg"},
               "nonveg": {"veg", "egg", "nonveg"}}[user.diet]
    if d.veg_type not in allowed or (user.diet == "jain" and not d.jain_friendly):
        return f"{d.name} does not fit your {user.diet} diet"
    return None


def eta(user, r: Restaurant, prep: int = 15) -> int:
    km = 5.0  # assumed when the user has no coordinates
    if user.lat is not None and user.lng is not None:
        a, b, c, d = map(math.radians, (user.lat, user.lng, r.lat, r.lng))
        h = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2
        km = 12742 * math.asin(math.sqrt(h))
    return prep + math.ceil(km / 25 * 60)  # 25 km/h


def search(db, user, query="", cuisine="", veg_only=False, max_price=None,
           min_rating=0.0, max_eta=None, city="", limit=10):
    q = select(Restaurant).where(func.lower(Restaurant.city) == (city or user.city).lower(),
                                 Restaurant.rating >= min_rating)
    if cuisine:
        q = q.where(Restaurant.cuisine.ilike(f"%{cuisine}%"))
    found = []
    for r in db.scalars(q.order_by(Restaurant.rating.desc())):
        dishes = [d for d in db.scalars(select(Dish).where(Dish.restaurant_id == r.id))
                  if not unsafe_reason(user, d)
                  and (not veg_only or d.veg_type == "veg")
                  and (max_price is None or d.price <= max_price)
                  and (query.lower() in d.name.lower() or query.lower() in r.name.lower())]
        if not dishes or not is_open(r):
            continue
        minutes = eta(user, r, min(d.prep_minutes for d in dishes))
        if max_eta is None or minutes <= max_eta:
            found.append(RestaurantOut(id=r.id, name=r.name, city=r.city, cuisine=r.cuisine,
                                       rating=r.rating, price_band=r.price_band,
                                       open_now=True, eta_minutes=minutes))
    return found[:limit]


def menu(db, user, restaurant_id: str, safe_only=True):
    if not db.get(Restaurant, restaurant_id):
        raise Refused("Unknown restaurant id")
    out = []
    for d in db.scalars(select(Dish).where(Dish.restaurant_id == restaurant_id)):
        safe = not unsafe_reason(user, d)
        if safe or not safe_only:
            out.append(DishOut.model_validate({**d.__dict__, "safe_for_you": safe}))
    return out


def _check(db, user, items: dict):
    """Returns (restaurant, lines, total, slowest prep). Raises if any rule is broken."""
    restaurant, lines, prep = None, [], 0
    for dish_id, qty in items.items():
        d = db.get(Dish, dish_id)
        if not d:
            raise Refused("Unknown dish id")
        if reason := unsafe_reason(user, d):
            raise Refused(reason)
        r = db.get(Restaurant, d.restaurant_id)
        if restaurant and r.id != restaurant.id:
            raise Refused("A cart can hold dishes from only one restaurant")
        if not is_open(r):
            raise Refused(f"{r.name} is closed")
        restaurant, prep = r, max(prep, d.prep_minutes)
        lines.append(Line(dish_id=d.id, name=d.name, quantity=qty, price=d.price))
    return restaurant, lines, sum(x.price * x.quantity for x in lines), prep


def _items(db, user) -> dict:
    cart = db.get(Cart, user.id)
    return dict(cart.items) if cart else {}


def _save(db, user, items: dict):
    db.merge(Cart(user_id=user.id, items=items))
    db.commit()


def view_cart(db, user) -> CartOut:
    r, lines, total, _ = _check(db, user, _items(db, user))
    warnings = []
    if total > user.budget:
        warnings.append(f"Total {total:.0f} is above your budget of {user.budget:.0f}")
    if total > 2000:
        warnings.append(f"Large order: {total:.0f} is above 2000, please confirm again")
    return CartOut(restaurant_id=r.id if r else None, items=lines, total=total, warnings=warnings)


def set_item(db, user, dish_id: str, quantity: int = 1) -> CartOut:
    """Sets the quantity (not adds to it). 0 removes the dish."""
    if not 0 <= quantity <= 20:
        raise Refused("Quantity must be between 0 and 20")
    items = _items(db, user)
    items.pop(dish_id, None)
    if quantity:
        items[dish_id] = quantity
        _check(db, user, items)
    _save(db, user, items)
    return view_cart(db, user)


def preview(db, user) -> PreviewOut:
    items = _items(db, user)
    if not items:
        raise Refused("Cart is empty")
    cart = view_cart(db, user)
    r, _, _, prep = _check(db, user, items)
    cid = secrets.token_urlsafe(12)
    db.add(Confirmation(id=cid, user_id=user.id, items=items, expires_at=time.time() + 300))
    db.commit()
    return PreviewOut(**cart.model_dump(), confirmation_id=cid, expires_in_seconds=300,
                      eta_minutes=eta(user, r, prep))


def place(db, user, confirmation_id: str, accept_warnings: bool = False) -> OrderOut:
    c = db.get(Confirmation, confirmation_id)
    if not c or c.user_id != user.id or c.used or c.expires_at < time.time():
        raise Refused("Invalid or expired confirmation id; call preview_order again")
    if c.items != _items(db, user):
        raise Refused("Cart changed after preview; call preview_order again")
    cart = view_cart(db, user)  # re-checks allergens, diet and opening hours
    if cart.warnings and not accept_warnings:
        raise Refused("Ask the user first, then set accept_warnings: " + "; ".join(cart.warnings))
    # Atomic claim: two simultaneous calls cannot both use the same id.
    claim = update(Confirmation).where(Confirmation.id == c.id, Confirmation.used.is_(False))
    if db.execute(claim.values(used=True)).rowcount != 1:
        raise Refused("Confirmation id already used")
    order = Order(id=secrets.token_hex(6), user_id=user.id, items=c.items,
                  total=cart.total, placed_at=time.time())
    db.add(order)
    db.merge(Cart(user_id=user.id, items={}))
    db.commit()
    return _out(order)


def _out(o: Order) -> OrderOut:
    step = min(int((time.time() - o.placed_at) // STEP_SECONDS), len(STATUSES) - 1)
    return OrderOut(order_id=o.id, total=o.total,
                    status="CANCELLED" if o.cancelled else STATUSES[step])


def _own(db, user, order_id: str) -> Order:
    o = db.get(Order, order_id)
    if not o or o.user_id != user.id:
        raise Refused("Order not found")
    return o


def track(db, user, order_id: str) -> OrderOut:
    return _out(_own(db, user, order_id))


def cancel(db, user, order_id: str) -> OrderOut:
    o = _own(db, user, order_id)
    if _out(o).status not in ("PLACED", "ACCEPTED"):
        raise Refused("Too late to cancel")
    o.cancelled = True
    db.commit()
    return _out(o)
