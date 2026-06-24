"""
ML inference service. Models are loaded ONCE at import time and reused
across requests (see original rationale: avoids per-request disk I/O).
"""

import json
from pathlib import Path

import joblib
import pandas as pd

from app.core.config import settings

ARTIFACTS_DIR = Path(settings.MODEL_ARTIFACTS_DIR)
MONTH_COLUMNS = [f"month_{m}" for m in range(1, 13)]


class MLService:
    def __init__(self):
        self._models: dict[str, object] = {}
        self._feature_columns: list[str] = []
        self._top_features: dict[str, dict] = {}
        self._load_artifacts()

    def _load_artifacts(self):
        metrics_path = ARTIFACTS_DIR / "metrics.json"
        if not metrics_path.exists():
            raise RuntimeError(
                f"No trained model artifacts found at {ARTIFACTS_DIR}. "
                "Run `python app/ml/generate_data.py && python app/ml/train.py` first."
            )
        with open(metrics_path) as f:
            metrics = json.load(f)

        self._feature_columns = metrics["feature_columns"]
        for name in ("random_forest", "xgboost"):
            model_path = ARTIFACTS_DIR / f"{name}.pkl"
            if model_path.exists():
                self._models[name] = joblib.load(model_path)
                self._top_features[name] = metrics.get(name, {}).get("top_features", {})

    def _build_feature_row(self, payload) -> pd.DataFrame:
        row = {
            "occupancy_rate": payload.occupancy_rate,
            "is_weekend": int(payload.is_weekend),
            "is_holiday": int(payload.is_holiday),
            "local_event_score": payload.local_event_score,
            "competitor_price": payload.competitor_price,
            "base_price": payload.base_price,
            "duration_of_stay": payload.duration_of_stay,
            "num_guests": payload.num_guests,
        }
        for col in MONTH_COLUMNS:
            row[col] = 0
        row[f"month_{int(payload.month)}"] = 1

        return pd.DataFrame([row])[self._feature_columns]

    def predict(self, payload, model_name: str | None = None) -> tuple[float, str]:
        model_name = model_name or settings.DEFAULT_MODEL
        if model_name not in self._models:
            raise ValueError(f"Model '{model_name}' is not available")

        X = self._build_feature_row(payload)
        predicted = float(self._models[model_name].predict(X)[0])
        return round(predicted, 2), model_name

    def get_top_features(self, model_name: str) -> dict:
        return self._top_features.get(model_name, {})


ml_service = MLService()
