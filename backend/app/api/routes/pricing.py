"""
Pricing routes — thin (validate -> delegate -> respond). Every route here
requires an authenticated hotel via get_current_hotel; business logic
lives in app/services/pricing_service.py.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_hotel, get_db
from app.models.prediction import Hotel
from app.schemas.pricing import (
    ExplainPriceRequest,
    ExplainPriceResponse,
    PredictPriceRequest,
    PredictPriceResponse,
)
from app.services.pricing_service import pricing_service

router = APIRouter(tags=["pricing"])


@router.post("/predict-price", response_model=PredictPriceResponse)
def predict_price(
    payload: PredictPriceRequest,
    db: Session = Depends(get_db),
    hotel: Hotel = Depends(get_current_hotel),
):
    try:
        return pricing_service.predict_price(db, hotel, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to generate price prediction") from e


@router.post("/explain-price", response_model=ExplainPriceResponse)
def explain_price(
    payload: ExplainPriceRequest,
    db: Session = Depends(get_db),
    hotel: Hotel = Depends(get_current_hotel),
):
    try:
        return pricing_service.explain_price(db, hotel, payload.prediction_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to generate AI explanation") from e
