"""
Shared FastAPI dependencies: DB session injection and the auth guard
that every hotel-scoped route depends on.
"""

import uuid

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db  # re-exported for `from app.api.deps import get_db`
from app.models.prediction import Hotel

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_hotel(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> Hotel:
    """Decodes the bearer token, loads the Hotel, or raises 401.

    Every endpoint that touches prediction data depends on this — it's
    the single chokepoint that enforces "you can only ever see your own
    hotel's data," so there's exactly one place to audit for that
    guarantee instead of trusting every route to remember it.
    """
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    hotel_id = decode_access_token(token)
    if hotel_id is None:
        raise credentials_error

    try:
        hotel = db.query(Hotel).filter(Hotel.id == uuid.UUID(hotel_id)).first()
    except ValueError:
        raise credentials_error

    if hotel is None:
        raise credentials_error

    return hotel
