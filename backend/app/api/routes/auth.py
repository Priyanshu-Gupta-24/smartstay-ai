from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_hotel, get_db
from app.models.prediction import Hotel
from app.schemas.auth import HotelLoginRequest, HotelOut, HotelSignupRequest, TokenResponse
from app.services.auth_service import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def signup(payload: HotelSignupRequest, db: Session = Depends(get_db)):
    try:
        return auth_service.signup(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.post("/login", response_model=TokenResponse)
def login(payload: HotelLoginRequest, db: Session = Depends(get_db)):
    try:
        return auth_service.login(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))


@router.get("/me", response_model=HotelOut)
def get_me(current_hotel: Hotel = Depends(get_current_hotel)):
    return current_hotel
