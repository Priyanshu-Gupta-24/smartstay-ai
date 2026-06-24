"""
Pricing orchestration service. Every method here takes the authenticated
`hotel` so persistence and lookups are always scoped to that tenant —
this is the second enforcement point of the multi-tenancy boundary
(the first being the get_current_hotel dependency itself).
"""

import uuid

from sqlalchemy.orm import Session

from app.models.prediction import Hotel, Prediction
from app.schemas.pricing import ExplainPriceResponse, PredictPriceRequest, PredictPriceResponse
from app.services.gemini_service import gemini_service
from app.services.ml_service import ml_service


class PricingService:
    @staticmethod
    def predict_price(
        db: Session, hotel: Hotel, payload: PredictPriceRequest
    ) -> PredictPriceResponse:
        model_name = payload.model.value if payload.model else None
        predicted_price, model_used = ml_service.predict(payload, model_name)

        final_price = round(predicted_price * (1 - payload.discount_pct / 100), 2)
        delta_pct = round((predicted_price - payload.base_price) / payload.base_price * 100, 2)

        record = Prediction(
            hotel_id=hotel.id,
            occupancy_rate=payload.occupancy_rate,
            month=int(payload.month),
            is_weekend=payload.is_weekend,
            is_holiday=payload.is_holiday,
            local_event_score=payload.local_event_score,
            competitor_price=payload.competitor_price,
            base_price=payload.base_price,
            duration_of_stay=payload.duration_of_stay,
            num_guests=payload.num_guests,
            discount_pct=payload.discount_pct,
            predicted_price=predicted_price,
            final_price=final_price,
            model_used=model_used,
        )
        db.add(record)
        db.commit()
        db.refresh(record)

        return PredictPriceResponse(
            prediction_id=record.id,
            predicted_price=predicted_price,
            final_price=final_price,
            model_used=model_used,
            base_price=payload.base_price,
            competitor_price=payload.competitor_price,
            price_delta_pct=delta_pct,
            discount_pct=payload.discount_pct,
        )

    @staticmethod
    def explain_price(db: Session, hotel: Hotel, prediction_id: uuid.UUID) -> ExplainPriceResponse:
        record = (
            db.query(Prediction)
            .filter(Prediction.id == prediction_id, Prediction.hotel_id == hotel.id)
            .first()
        )
        if record is None:
            raise ValueError("Prediction not found")

        top_features = ml_service.get_top_features(record.model_used)

        explanation = gemini_service.explain_price(
            base_price=record.base_price,
            competitor_price=record.competitor_price,
            predicted_price=record.predicted_price,
            occupancy_rate=record.occupancy_rate,
            month=record.month,
            is_weekend=record.is_weekend,
            is_holiday=record.is_holiday,
            local_event_score=record.local_event_score,
            duration_of_stay=record.duration_of_stay,
            num_guests=record.num_guests,
            discount_pct=record.discount_pct,
            top_features=top_features,
        )

        record.ai_explanation = explanation["summary"]
        record.revenue_impact_pct = explanation["expected_revenue_impact_pct"]
        db.commit()

        return ExplainPriceResponse(
            prediction_id=record.id,
            direction=explanation["direction"],
            summary=explanation["summary"],
            demand_drivers=explanation["demand_drivers"],
            expected_revenue_impact_pct=explanation["expected_revenue_impact_pct"],
            recommendation=explanation["recommendation"],
        )


pricing_service = PricingService()
