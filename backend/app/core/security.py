"""
Auth primitives: password hashing (bcrypt via passlib) and JWT
encode/decode (python-jose). Kept separate from the route/service layer
so the actual crypto logic isn't scattered across files where it's
easy to get subtly wrong.
"""

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain_password: str) -> str:
    return pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(subject: str) -> str:
    """`subject` is the hotel's id (as a string) — kept minimal on purpose;
    the token is just proof-of-identity, not a place to stash extra data
    that would then need invalidation logic if it changed."""
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> str | None:
    """Returns the hotel id (sub claim) if the token is valid, else None.
    Returning None instead of raising lets the caller decide the HTTP
    response (401) rather than coupling this module to FastAPI."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload.get("sub")
    except JWTError:
        return None
