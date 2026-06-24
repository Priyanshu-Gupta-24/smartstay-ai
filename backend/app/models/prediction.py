"""
ORM models: Hotel (the authenticated tenant) and Prediction.

Design decision: predictions are now scoped to a hotel via `hotel_id`.
This is the multi-tenancy boundary — every query in the service layer
filters by hotel_id so one hotel can never see another's pricing history.
That's enforced at the service layer (not just the route layer) so it's
impossible to forget on a new endpoint without it being obvious in review.
"""

import uuid

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base


class Hotel(Base):
    """A registered property/host account — the tenant boundary for auth."""

    __tablename__ = "hotels"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    city = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    predictions = relationship("Prediction", back_populates="hotel")


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    hotel_id = Column(Uuid, ForeignKey("hotels.id"), nullable=False, index=True)

    # Input features
    occupancy_rate = Column(Float, nullable=False)
    month = Column(Integer, nullable=False)  # 1-12
    is_weekend = Column(Boolean, nullable=False)
    is_holiday = Column(Boolean, nullable=False)
    local_event_score = Column(Float, nullable=False)
    competitor_price = Column(Float, nullable=False)
    base_price = Column(Float, nullable=False)
    duration_of_stay = Column(Integer, nullable=False)  # nights
    num_guests = Column(Integer, nullable=False)
    discount_pct = Column(Float, nullable=False, default=0.0)

    # Model output
    predicted_price = Column(Float, nullable=False)
    final_price = Column(Float, nullable=False)  # predicted_price after discount applied
    model_used = Column(String, nullable=False)

    # Filled in later by /explain-price
    ai_explanation = Column(Text, nullable=True)
    revenue_impact_pct = Column(Float, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    hotel = relationship("Hotel", back_populates="predictions")
