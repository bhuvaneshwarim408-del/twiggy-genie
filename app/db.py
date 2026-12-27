"""Database connection. SQLite on your laptop, Postgres when DATABASE_URL is set."""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

url = os.getenv("DATABASE_URL", "sqlite:///twiggy.db")
# Hosts give "postgresql://..."; SQLAlchemy needs to know we use the psycopg driver.
url = url.replace("postgresql://", "postgresql+psycopg://", 1)

engine = create_engine(url, pool_pre_ping=True)
Session = sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """One session per request, always closed afterwards."""
    with Session() as db:
        yield db
