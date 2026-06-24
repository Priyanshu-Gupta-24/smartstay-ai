from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_hotel, get_db
from app.models.prediction import Hotel, Prediction
from app.schemas.pricing import PredictionHistoryResponse

router = APIRouter(tags=["history"])


@router.get("/history", response_model=PredictionHistoryResponse)
def get_history(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    hotel: Hotel = Depends(get_current_hotel),
):
    base_query = db.query(Prediction).filter(Prediction.hotel_id == hotel.id)
    total = base_query.count()
    items = (
        base_query.order_by(Prediction.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return PredictionHistoryResponse(total=total, items=items)
