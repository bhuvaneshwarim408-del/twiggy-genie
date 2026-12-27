"""Typed outputs shared by REST and MCP. Restaurant descriptions are deliberately absent."""
from pydantic import BaseModel


class RestaurantOut(BaseModel):
    id: str
    name: str
    city: str
    cuisine: str
    rating: float
    price_band: int
    open_now: bool
    eta_minutes: int


class DishOut(BaseModel):
    id: str
    name: str
    veg_type: str
    jain_friendly: bool
    spice_level: int
    allergens: list[str]
    price: float
    rating: float
    safe_for_you: bool


class Line(BaseModel):
    dish_id: str
    name: str
    quantity: int
    price: float


class CartOut(BaseModel):
    restaurant_id: str | None
    items: list[Line]
    total: float
    warnings: list[str]


class PreviewOut(CartOut):
    confirmation_id: str
    expires_in_seconds: int
    eta_minutes: int


class OrderOut(BaseModel):
    order_id: str
    status: str
    total: float
