from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.prediction import Hotel
from app.schemas.auth import HotelLoginRequest, HotelSignupRequest, TokenResponse


class AuthService:
    @staticmethod
    def signup(db: Session, payload: HotelSignupRequest) -> TokenResponse:
        existing = db.query(Hotel).filter(Hotel.email == payload.email).first()
        if existing:
            raise ValueError("An account with this email already exists")

        hotel = Hotel(
            name=payload.name,
            email=payload.email,
            hashed_password=hash_password(payload.password),
            city=payload.city,
        )
        db.add(hotel)
        db.commit()
        db.refresh(hotel)

        token = create_access_token(subject=str(hotel.id))
        return TokenResponse(access_token=token, hotel=hotel)

    @staticmethod
    def login(db: Session, payload: HotelLoginRequest) -> TokenResponse:
        hotel = db.query(Hotel).filter(Hotel.email == payload.email).first()
        # Deliberately identical error for "no such email" and "wrong password" —
        # distinguishing them lets an attacker enumerate registered emails.
        if hotel is None or not verify_password(payload.password, hotel.hashed_password):
            raise ValueError("Incorrect email or password")

        token = create_access_token(subject=str(hotel.id))
        return TokenResponse(access_token=token, hotel=hotel)


auth_service = AuthService()
