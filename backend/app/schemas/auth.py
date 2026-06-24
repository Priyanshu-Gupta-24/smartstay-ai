import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class HotelSignupRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8, description="Minimum 8 characters")
    city: str = Field(..., min_length=2, max_length=100)


class HotelLoginRequest(BaseModel):
    email: EmailStr
    password: str


class HotelOut(BaseModel):
    id: uuid.UUID
    name: str
    email: EmailStr
    city: str

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    hotel: HotelOut
