"""
Model Training: Random Forest vs XGBoost (India / INR dataset)

Target is `predicted_price` — the recommended rate BEFORE any promo
discount. discount_pct is deliberately NOT a model feature: in the
synthetic generator (and in real revenue management) the discount is a
business lever applied on top of the recommended price, not a demand
signal that should influence what the "right" price is. Mixing the two
would let the model learn a spurious discount->price relationship.
"""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor

BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "bookings.csv"
ARTIFACTS_DIR = BASE_DIR / "artifacts"

MONTH_COLUMNS = [f"month_{m}" for m in range(1, 13)]
FEATURE_COLUMNS = [
    "occupancy_rate",
    *MONTH_COLUMNS,
    "is_weekend",
    "is_holiday",
    "local_event_score",
    "competitor_price",
    "base_price",
    "duration_of_stay",
    "num_guests",
]
TARGET_COLUMN = "predicted_price"


def load_and_encode() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    month_dummies = pd.get_dummies(df["month"], prefix="month")
    for col in MONTH_COLUMNS:
        if col not in month_dummies.columns:
            month_dummies[col] = 0
    df = pd.concat([df, month_dummies], axis=1)
    return df


def train_and_evaluate():
    df = load_and_encode()
    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    models = {
        "random_forest": RandomForestRegressor(
            n_estimators=200, max_depth=12, min_samples_leaf=3, random_state=42, n_jobs=-1
        ),
        "xgboost": XGBRegressor(
            n_estimators=300,
            max_depth=6,
            learning_rate=0.05,
            subsample=0.9,
            colsample_bytree=0.9,
            random_state=42,
            n_jobs=-1,
        ),
    }

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    results = {}

    for name, model in models.items():
        model.fit(X_train, y_train)
        preds = model.predict(X_test)

        rmse = float(np.sqrt(mean_squared_error(y_test, preds)))
        mae = float(mean_absolute_error(y_test, preds))
        r2 = float(r2_score(y_test, preds))

        importances = dict(zip(FEATURE_COLUMNS, map(float, model.feature_importances_)))
        top_features = dict(
            sorted(importances.items(), key=lambda kv: kv[1], reverse=True)[:5]
        )

        results[name] = {"rmse": rmse, "mae": mae, "r2": r2, "top_features": top_features}

        joblib.dump(model, ARTIFACTS_DIR / f"{name}.pkl")
        print(f"[{name}] RMSE={rmse:.2f}  MAE={mae:.2f}  R2={r2:.4f}")

    best_model = min(results, key=lambda k: results[k]["rmse"])
    results["best_model"] = best_model
    results["feature_columns"] = FEATURE_COLUMNS

    with open(ARTIFACTS_DIR / "metrics.json", "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nBest model by RMSE: {best_model}")
    print(f"Artifacts saved to: {ARTIFACTS_DIR}")
    return results


if __name__ == "__main__":
    train_and_evaluate()
