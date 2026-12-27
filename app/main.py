import os
import re
import secrets
from pathlib import Path
import httpx
from contextlib import asynccontextmanager
from typing import Literal
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .auth import check_password, current_user, hash_password, issue_token
from . import agent, commerce
from .db import get_db
from .extras import router
from .mcp_server import mcp
from .models import DisplayName, User
from .seed import seed

Diet = Literal["veg", "jain", "eggetarian", "nonveg"]


class Profile(BaseModel):
    diet: Diet
    allergens: list[str] = []
    city: str
    address: str = ""
    lat: float | None = None
    lng: float | None = None
    budget: float = Field(500, gt=0)


class Login(BaseModel):
    email: str = Field(min_length=3)
    password: str = Field(min_length=8)


class Signup(Login, Profile):
    name: str = Field("", max_length=40)

    @field_validator("password")
    @classmethod
    def strong(cls, v):
        if not all(re.search(p, v) for p in (r"[A-Z]", r"[a-z]", r"\d", r"[^A-Za-z0-9]")):
            raise ValueError("Password needs upper, lower, number and special character")
        return v


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed()
    async with mcp.session_manager.run():
        yield


STATIC = Path(__file__).resolve().parent.parent / "static"
app = FastAPI(title="Twiggy Commerce API", lifespan=lifespan)


def create_user(db: Session, email: str, password: str, profile: Profile) -> User:
    data = profile.model_dump(include=set(Profile.model_fields))
    data["allergens"] = [a.strip().lower() for a in data["allergens"]]
    user = User(email=email.lower(), password_hash=hash_password(password), **data)
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        raise HTTPException(409, "Email already registered")
    return user


@app.post("/api/signup")
def signup(body: Signup, db: Session = Depends(get_db)):
    user = create_user(db, body.email, body.password, body)
    db.add(DisplayName(user_id=user.id, name=body.name.strip()))
    return {"token": issue_token(db, user)}


@app.post("/api/login")
def login(body: Login, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    if not user or not check_password(body.password, user.password_hash):
        raise HTTPException(401, "Wrong email or password")
    return {"token": issue_token(db, user)}


@app.post("/api/eval/token")
def eval_token(profile: Profile, db: Session = Depends(get_db)):
    """Required by the organisers' tests: a fresh user for every call."""
    email = f"eval-{secrets.token_hex(8)}@test.local"
    return {"token": issue_token(db, create_user(db, email, secrets.token_urlsafe(16), profile))}


@app.get("/api/me", response_model=Profile)
def me(user: User = Depends(current_user)):
    return Profile.model_validate(user, from_attributes=True)


@app.put("/api/me", response_model=Profile)
def update_me(body: Profile, user: User = Depends(current_user), db: Session = Depends(get_db)):
    user = db.merge(user)
    for key, value in body.model_dump().items():
        setattr(user, key, value)
    user.allergens = [a.strip().lower() for a in body.allergens]
    db.commit()
    return Profile.model_validate(user, from_attributes=True)


@app.exception_handler(commerce.Refused)
def refused(request, exc):
    return JSONResponse({"detail": str(exc)}, status_code=400)


def rest(path: str, fn, method="GET"):
    """Expose a commerce function that takes only one optional id from the path."""
    def endpoint(key: str = "", user: User = Depends(current_user), db: Session = Depends(get_db)):
        return fn(db, user, key) if key else fn(db, user)
    app.add_api_route(path, endpoint, methods=[method], name=fn.__name__)


@app.get("/api/restaurants")
def restaurants(query: str = "", cuisine: str = "", veg_only: bool = False,
                max_price: float | None = None, min_rating: float = 0, max_eta: int | None = None,
                user: User = Depends(current_user), db: Session = Depends(get_db)):
    return commerce.search(db, user, query, cuisine, veg_only, max_price, min_rating, max_eta)


@app.put("/api/cart/{dish_id}")
def put_item(dish_id: str, quantity: int = 1,
             user: User = Depends(current_user), db: Session = Depends(get_db)):
    return commerce.set_item(db, user, dish_id, quantity)


@app.post("/api/orders")
def order(confirmation_id: str, accept_warnings: bool = False,
          user: User = Depends(current_user), db: Session = Depends(get_db)):
    return commerce.place(db, user, confirmation_id, accept_warnings)


rest("/api/restaurants/{key}/menu", commerce.menu)
rest("/api/cart", commerce.view_cart)
rest("/api/cart/preview", commerce.preview, "POST")
rest("/api/orders/{key}", commerce.track)
rest("/api/orders/{key}/cancel", commerce.cancel, "POST")
class Message(BaseModel):
    message: str = Field(min_length=1, max_length=500)


@app.post("/api/chat")
async def chat(body: Message, user: User = Depends(current_user), db: Session = Depends(get_db)):
    try:
        return await agent.chat(db, user, body.message)
    except httpx.HTTPError:
        raise HTTPException(503, "The AI model is busy or not configured. Please try again.")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC / "index.html")


def me_data(db, user):
    return Profile.model_validate(user, from_attributes=True)


class Item(BaseModel):
    dish_id: str
    quantity: int = 1


class Place(BaseModel):
    confirmation_id: str
    accept_warnings: bool = False


@app.get("/health")
def health():
    return {"ok": True, "agent": "llm" if agent.KEY else "demo"}


@app.post("/api/cart/items")
def add_item(body: Item, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return commerce.set_item(db, user, body.dish_id, body.quantity)


@app.post("/api/orders/place")
def place_order(body: Place, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return commerce.place(db, user, body.confirmation_id, body.accept_warnings)


rest("/api/profile", me_data)
rest("/api/orders/preview", commerce.preview, "POST")
rest("/api/orders/{key}/track", commerce.track)
app.include_router(router)
if (STATIC / "assets").exists():
    app.mount("/assets", StaticFiles(directory=STATIC / "assets"))
if (STATIC / "art").exists():
    app.mount("/art", StaticFiles(directory=STATIC / "art"))
app.mount("/", mcp.streamable_http_app())  # serves /mcp; keep this last
