"""MCP tools: thin wrappers around commerce.py, authenticated by the bearer token."""
from mcp.server.fastmcp import Context, FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from . import commerce
from .auth import user_from_token
from .db import Session
from .schemas import CartOut, DishOut, OrderOut, PreviewOut, RestaurantOut

mcp = FastMCP("twiggy", stateless_http=True, json_response=True,
              transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False))


def run(ctx: Context, fn, *args):
    header = ctx.request_context.request.headers.get("authorization", "")
    with Session() as db:
        user = user_from_token(db, header.removeprefix("Bearer "))
        if not user:
            raise ValueError("Missing or invalid bearer token")
        return fn(db, user, *args)


@mcp.tool()
def search_restaurants(ctx: Context, query: str = "", cuisine: str = "", veg_only: bool = False,
                       max_price: float | None = None, min_rating: float = 0,
                       max_eta: int | None = None, city: str = "") -> list[RestaurantOut]:
    """Open restaurants with dishes safe for this user. query matches a dish or restaurant name."""
    return run(ctx, commerce.search, query, cuisine, veg_only, max_price, min_rating, max_eta, city)


@mcp.tool()
def get_menu(ctx: Context, restaurant_id: str) -> list[DishOut]:
    """Dishes that fit this user's diet and allergens."""
    return run(ctx, commerce.menu, restaurant_id)


@mcp.tool()
def add_to_cart(ctx: Context, dish_id: str, quantity: int = 1) -> CartOut:
    """Set a dish's quantity in the cart. 0 removes it."""
    return run(ctx, commerce.set_item, dish_id, quantity)


@mcp.tool()
def view_cart(ctx: Context) -> CartOut:
    """Show the cart."""
    return run(ctx, commerce.view_cart)


@mcp.tool()
def preview_order(ctx: Context) -> PreviewOut:
    """Get a confirmation id. Show this to the user and wait for a yes."""
    return run(ctx, commerce.preview)


@mcp.tool()
def place_order(ctx: Context, confirmation_id: str, accept_warnings: bool = False) -> OrderOut:
    """Place the order only after the user says yes."""
    return run(ctx, commerce.place, confirmation_id, accept_warnings)


@mcp.tool()
def track_order(ctx: Context, order_id: str) -> OrderOut:
    """Current order status."""
    return run(ctx, commerce.track, order_id)


@mcp.tool()
def cancel_order(ctx: Context, order_id: str) -> OrderOut:
    """Cancel before preparation starts."""
    return run(ctx, commerce.cancel, order_id)
