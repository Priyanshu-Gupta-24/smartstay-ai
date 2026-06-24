"""
Synthetic Hotel Booking Data Generator — India-focused, INR pricing.

Design notes:
- final_price is a deterministic function of the features plus small
  noise (see train.py docstring for why this matters).
- Month multipliers approximate real Indian hotel demand patterns:
  Oct-Mar is the broad peak tourist season for most of the country
  (cool, dry weather — Rajasthan, Goa, Kerala backwaters all peak here);
  Apr-Jun is hot but hill-station demand offsets some of that;
  Jul-Sep is monsoon — broadly the lowest-demand stretch outside a few
  hill-station/monsoon-tourism pockets. This is a simplification (India
  is climatically huge), but it's a defensible average, which is all a
  synthetic dataset needs to be.
- Prices are scaled to a plausible INR range for a 3-star-to-boutique
  segment (₹1,500–₹12,000/night) rather than reusing US dollar figures.
"""

import numpy as np
import pandas as pd
from pathlib import Path

RANDOM_SEED = 42
N_ROWS = 8000

MONTH_MULTIPLIER = {
    1: 1.20, 2: 1.15, 3: 1.05,    # Jan-Mar: peak winter tourist season
    4: 0.95, 5: 0.90, 6: 0.95,    # Apr-Jun: hot, moderate (hill stations offset)
    7: 0.80, 8: 0.80, 9: 0.85,    # Jul-Sep: monsoon, lowest demand
    10: 1.10, 11: 1.20, 12: 1.30, # Oct-Dec: peak season ramps into holidays
}


def generate_dataset(n_rows: int = N_ROWS, seed: int = RANDOM_SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    occupancy_rate = rng.beta(a=2.5, b=2.0, size=n_rows)
    month = rng.integers(1, 13, size=n_rows)
    is_weekend = rng.choice([0, 1], size=n_rows, p=[0.71, 0.29])
    is_holiday = rng.choice([0, 1], size=n_rows, p=[0.92, 0.08])
    local_event_score = np.clip(rng.gamma(shape=1.5, scale=1.5, size=n_rows), 0, 10)
    duration_of_stay = rng.choice(
        [1, 2, 3, 4, 5, 7, 10, 14], size=n_rows, p=[0.30, 0.28, 0.15, 0.10, 0.07, 0.05, 0.03, 0.02]
    )
    num_guests = rng.choice([1, 2, 3, 4, 5, 6], size=n_rows, p=[0.20, 0.45, 0.12, 0.15, 0.05, 0.03])
    discount_pct = np.clip(rng.choice(
        [0, 0, 0, 5, 10, 15, 20, 25], size=n_rows, p=[0.45, 0.1, 0.05, 0.1, 0.1, 0.1, 0.05, 0.05]
    ), 0, 75)

    # INR base price: ₹1,500–₹12,000/night, right-skewed (more budget/mid than luxury)
    base_price = rng.lognormal(mean=8.3, sigma=0.35, size=n_rows).clip(1500, 12000)
    competitor_price = base_price * rng.normal(loc=1.0, scale=0.12, size=n_rows)
    competitor_price = competitor_price.clip(1200, 14000)

    month_mult = np.array([MONTH_MULTIPLIER[m] for m in month])

    # --- Core pricing logic ---
    occupancy_mult = 0.85 + 0.5 * occupancy_rate
    weekend_mult = 1 + 0.10 * is_weekend
    holiday_mult = 1 + 0.22 * is_holiday
    event_mult = 1 + 0.04 * local_event_score
    competitor_pull = 0.5 * (competitor_price - base_price) / base_price
    # Longer stays and bigger groups both nudge price slightly (more
    # consumption of amenities/housekeeping), but the effect is small
    # relative to occupancy/season — matches real revenue-management intuition.
    duration_mult = 1 - 0.005 * np.clip(duration_of_stay - 1, 0, 14)  # small long-stay discount built into demand price
    guest_mult = 1 + 0.03 * np.clip(num_guests - 2, 0, 4)

    predicted_price = (
        base_price
        * occupancy_mult
        * month_mult
        * weekend_mult
        * holiday_mult
        * event_mult
        * (1 + competitor_pull * 0.3)
        * duration_mult
        * guest_mult
    )

    noise = rng.normal(loc=1.0, scale=0.03, size=n_rows)
    predicted_price = (predicted_price * noise).clip(1000, 30000)

    # final_price is what the guest actually pays after the promo discount
    final_price = (predicted_price * (1 - discount_pct / 100)).round(2)
    predicted_price = predicted_price.round(2)

    df = pd.DataFrame(
        {
            "occupancy_rate": occupancy_rate.round(3),
            "month": month,
            "is_weekend": is_weekend,
            "is_holiday": is_holiday,
            "local_event_score": local_event_score.round(2),
            "competitor_price": competitor_price.round(2),
            "base_price": base_price.round(2),
            "duration_of_stay": duration_of_stay,
            "num_guests": num_guests,
            "discount_pct": discount_pct,
            "predicted_price": predicted_price,
            "final_price": final_price,
        }
    )
    return df


if __name__ == "__main__":
    df = generate_dataset()
    out_path = Path(__file__).parent / "data" / "bookings.csv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    print(f"Generated {len(df)} rows -> {out_path}")
    print(df.describe(include="all").T)
