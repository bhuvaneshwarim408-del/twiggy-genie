"""Load the dataset into the database. Safe to run again: it skips if already loaded."""
import json
from pathlib import Path
from sqlalchemy import select
from .db import Base, Session, engine
from .models import Dish, Restaurant

DATA = Path(__file__).resolve().parent.parent / "data"


def seed():
    Base.metadata.create_all(engine)
    with Session() as db:
        if db.scalar(select(Restaurant).limit(1)):
            return
        for model, file in ((Restaurant, "restaurants.json"), (Dish, "dishes.json")):
            rows = json.loads((DATA / file).read_text(encoding="utf-8"))
            db.add_all(model(**row) for row in rows)
            db.flush()  # restaurants must exist before dishes point to them
        db.commit()
