"""
Pydantic schemas — the contract layer between API and clients.

Kept separate from SQLAlchemy models (app/models/) on purpose: ORM models
describe the DB shape, schemas describe the wire shape.
"""

import uuid
from datetime import datetime
from enum import Enum, IntEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Month(IntEnum):
    """Calendar month, 1-12. Replaces the old `season` categorical field —
    month is the actual signal hotels plan around (e.g. October-March is
    India's peak tourist season in most regions), and it lets the model
    learn finer-grained seasonality than a 4-bucket season ever could."""

    JANUARY = 1
    FEBRUARY = 2
    MARCH = 3
    APRIL = 4
    MAY = 5
    JUNE = 6
    JULY = 7
    AUGUST = 8
    SEPTEMBER = 9
    OCTOBER = 10
    NOVEMBER = 11
    DECEMBER = 12


class ModelChoice(str, Enum):
    random_forest = "random_forest"
    xgboost = "xgboost"


# ---------- /predict-price ----------

class PredictPriceRequest(BaseModel):
    occupancy_rate: float = Field(..., ge=0, le=1, description="0.0–1.0")
    month: Month
    is_weekend: bool
    is_holiday: bool
    local_event_score: float = Field(..., ge=0, le=10)
    competitor_price: float = Field(..., gt=0, description="In INR (₹)")
    base_price: float = Field(..., gt=0, description="In INR (₹)")
    duration_of_stay: int = Field(..., ge=1, le=30, description="Nights")
    num_guests: int = Field(..., ge=1, le=20)
    discount_pct: float = Field(default=0.0, ge=0, le=75, description="Promo discount to apply, %")
    model: ModelChoice | None = Field(
        default=None, description="Defaults to server's DEFAULT_MODEL if omitted"
    )

    @field_validator("competitor_price", "base_price")
    @classmethod
    def reasonable_price(cls, v: float) -> float:
        if v > 200_000:
            raise ValueError("Price seems unrealistically high (>₹2,00,000)")
        return v


class PredictPriceResponse(BaseModel):
    prediction_id: uuid.UUID
    predicted_price: float = Field(..., description="Recommended rate before discount, in INR")
    final_price: float = Field(..., description="Recommended rate after discount_pct applied")
    model_used: str
    base_price: float
    competitor_price: float
    price_delta_pct: float = Field(..., description="% change vs base_price")
    discount_pct: float

    model_config = ConfigDict(protected_namespaces=())


# ---------- /explain-price ----------

class ExplainPriceRequest(BaseModel):
    prediction_id: uuid.UUID


class ExplainPriceResponse(BaseModel):
    prediction_id: uuid.UUID
    direction: str  # "increase" | "decrease" | "no_change"
    summary: str
    demand_drivers: list[str]
    expected_revenue_impact_pct: float
    recommendation: str


# ---------- /history ----------

class PredictionHistoryItem(BaseModel):
    id: uuid.UUID
    occupancy_rate: float
    month: int
    is_weekend: bool
    is_holiday: bool
    local_event_score: float
    competitor_price: float
    base_price: float
    duration_of_stay: int
    num_guests: int
    discount_pct: float
    predicted_price: float
    final_price: float
    model_used: str
    ai_explanation: str | None
    revenue_impact_pct: float | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, protected_namespaces=())


class PredictionHistoryResponse(BaseModel):
    total: int
    items: list[PredictionHistoryItem]


# ---------- /dashboard ----------

class DashboardResponse(BaseModel):
    total_predictions: int
    average_predicted_price: float
    average_price_delta_pct: float
    model_usage_split: dict[str, int]
    price_trend: list[dict]  # [{date, avg_price}]

    model_config = ConfigDict(protected_namespaces=())
