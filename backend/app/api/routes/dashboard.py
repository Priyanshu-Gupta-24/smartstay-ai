"""
Dashboard aggregation route — scoped to the authenticated hotel.
"""

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_current_hotel, get_db
from app.models.prediction import Hotel, Prediction
from app.schemas.pricing import DashboardResponse

from datetime import timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard(db: Session = Depends(get_db), hotel: Hotel = Depends(get_current_hotel)):
    base_query = db.query(Prediction).filter(Prediction.hotel_id == hotel.id)
    total = base_query.with_entities(func.count(Prediction.id)).scalar() or 0

    if total == 0:
        return DashboardResponse(
            total_predictions=0,
            average_predicted_price=0,
            average_price_delta_pct=0,
            model_usage_split={},
            price_trend=[],
        )

    avg_price = base_query.with_entities(func.avg(Prediction.predicted_price)).scalar() or 0
    avg_delta = (
        base_query.with_entities(
            func.avg(
                (Prediction.predicted_price - Prediction.base_price) / Prediction.base_price * 100
            )
        ).scalar()
        or 0
    )

    model_split_rows = (
        db.query(Prediction.model_used, func.count(Prediction.id))
        .filter(Prediction.hotel_id == hotel.id)
        .group_by(Prediction.model_used)
        .all()
    )
    model_usage_split = {name: count for name, count in model_split_rows}

    trend_rows = (
        db.query(
            Prediction.id,
            Prediction.created_at,
            Prediction.predicted_price,
            Prediction.month,
            Prediction.occupancy_rate,
        )
        .filter(Prediction.hotel_id == hotel.id)
        .order_by(Prediction.created_at)
        .all()
    )
    price_trend = [{"date": row.created_at.replace(tzinfo=timezone.utc).astimezone(IST).strftime("%d %b %H:%M"), "avg_price": round(float(row.predicted_price), 2), "month":row.month, "occupancy":round(float(row.occupancy_rate), 2)} for row in trend_rows]

    return DashboardResponse(
        total_predictions=total,
        average_predicted_price=round(float(avg_price), 2),
        average_price_delta_pct=round(float(avg_delta), 2),
        model_usage_split=model_usage_split,
        price_trend=price_trend,
    )
