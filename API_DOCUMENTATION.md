# API
Full request and response schemas: `/docs` on the running app.
Send `Authorization: Bearer <token>` (not needed for signup, login, eval token, health and group links).

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/signup` | Signup |
| POST | `/api/login` | Login |
| POST | `/api/eval/token` | Eval Token |
| GET | `/api/me` | Me |
| PUT | `/api/me` | Update Me |
| GET | `/api/restaurants` | Restaurants |
| PUT | `/api/cart/{dish_id}` | Put Item |
| POST | `/api/orders` | Order |
| GET | `/api/restaurants/{key}/menu` | Menu |
| GET | `/api/cart` | View Cart |
| POST | `/api/cart/preview` | Preview |
| GET | `/api/orders/{key}` | Track |
| POST | `/api/orders/{key}/cancel` | Cancel |
| POST | `/api/chat` | Chat |
| GET | `/health` | Health |
| POST | `/api/cart/items` | Add Item |
| POST | `/api/orders/place` | Place Order |
| GET | `/api/profile` | Me Data |
| POST | `/api/orders/preview` | Preview |
| GET | `/api/orders/{key}/track` | Track |
| POST | `/api/group` | Create Group |
| GET | `/api/group/{code}` | View Group |
| POST | `/api/group/{code}/items` | Add To Group |
| GET | `/api/suggestions` | Suggestions |
