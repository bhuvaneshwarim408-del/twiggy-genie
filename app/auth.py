"""Passwords and bearer tokens. We never store either one in plain text."""
import hashlib
import hmac
import secrets
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from .db import get_db
from .models import Token, User

bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)  # different for every user
    key = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return f"{salt.hex()}:{key.hex()}"


def check_password(password: str, stored: str) -> bool:
    salt, key = stored.split(":")
    new = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1)
    return hmac.compare_digest(new.hex(), key)


def _digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def issue_token(db: Session, user: User) -> str:
    token = secrets.token_urlsafe(32)
    db.add(Token(token_hash=_digest(token), user_id=user.id))
    db.commit()
    return token


def user_from_token(db: Session, token: str) -> User | None:
    """Shared by the REST API now and the MCP server next."""
    row = db.get(Token, _digest(token))
    return db.get(User, row.user_id) if row else None


def current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    user = user_from_token(db, creds.credentials) if creds else None
    if not user:
        raise HTTPException(401, "Missing or invalid token")
    return user
