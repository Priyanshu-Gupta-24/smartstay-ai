<div align="center">

# SmartStay AI
### Dynamic Pricing Assistant for Indian Hotels & Homestays

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![XGBoost](https://img.shields.io/badge/XGBoost-2.1-006400)](https://xgboost.readthedocs.io/)
[![Gemini](https://img.shields.io/badge/Gemini-2.5_Flash-8E75B2?logo=googlegemini&logoColor=white)](https://ai.google.dev/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)

</div>

---

## What it does

SmartStay AI helps Indian hotel and homestay owners set the right room price each night. Enter the current occupancy, month, length of stay, number of guests, and what nearby competitors are charging — the system recommends an optimal rate in ₹ and explains why using Gemini AI.

Each property registers its own account. All pricing history and analytics are private to that property.

```
React (TypeScript) ──▶ FastAPI ──▶ PostgreSQL
                           │
                           ├──▶ RandomForest / XGBoost
                           └──▶ Gemini API
```

---

## Features


- **ML price prediction** — RandomForest and XGBoost trained side-by-side; XGBoost is used by default (lower error rate)
- **India-specific seasonality** — month-based demand patterns calibrated to Indian travel (Oct–Mar peak, Jul–Sep monsoon)
- **Inputs** — occupancy rate, month, weekend/holiday, local event score, competitor price, base price, length of stay, guest count, promo discount
- **Gemini explanations** — structured demand drivers, expected revenue impact, and a pricing recommendation; grounded in the model's actual feature importances
- **Per-property accounts** — JWT authentication with bcrypt password hashing
- **Dashboard** — average price, price trend chart, model usage breakdown
- **Quote ledger** — full history with expandable AI explanations per quote
- **Data isolation** — one hotel cannot see another's data

---

## Tech stack

| Layer | Tech |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy, Pydantic |
| Auth | JWT (python-jose), bcrypt (passlib) |
| ML | scikit-learn, XGBoost, pandas, joblib |
| AI | Google Gemini 2.5 Flash |
| Database | PostgreSQL 16 |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS v4, Recharts |
| Infrastructure | Docker, Docker Compose |

---

## Model performance

Trained on 8,000 synthetic INR bookings (80/20 split):

| Model | RMSE (₹) | MAE (₹) | R² |
|---|---|---|---|
| Random Forest | 698 | 433 | 0.915 |
| **XGBoost** | **414** | **221** | **0.970** |

Top features: `base_price`, `month_12` (December), `month_1` (January), `competitor_price`

---

## Running it

```bash
cp backend/.env.example backend/.env
# Add your GEMINI_API_KEY and a SECRET_KEY to backend/.env

docker compose up --build
```

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| API docs | http://localhost:8000/docs |

First build takes ~5 minutes — the ML models are trained during the Docker build step. Subsequent starts are fast.

---

## Project structure

```
smartstay-ai/
├── backend/
│   ├── app/
│   │   ├── core/          config, JWT/bcrypt security
│   │   ├── api/routes/    auth, predict-price, explain-price, history, dashboard
│   │   ├── models/        Hotel + Prediction ORM models
│   │   ├── schemas/       Pydantic request/response contracts
│   │   ├── services/      auth, ml, gemini, pricing logic
│   │   └── ml/            data generator, training script, saved artifacts
│   └── tests/             11 pytest cases
├── frontend/
│   └── src/
│       ├── api/           Axios client with bearer-token interceptor
│       ├── context/       Auth session state
│       ├── components/    AuthScreen, Dashboard, PricingForm,
│       │                  ExplanationPanel, HistoryTable
│       └── types/         TypeScript interfaces mirroring backend schemas
└── docker-compose.yml
```

---

## Environment variables

**`backend/.env`**

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `SECRET_KEY` | JWT signing key |
| `GEMINI_API_KEY` | Google Gemini API key (free at aistudio.google.com) |
| `DEFAULT_MODEL` | `xgboost` or `random_forest` |

**`frontend/.env`**

| Variable | Description |
|---|---|
| `VITE_API_BASE_URL` | Backend URL e.g. `http://localhost:8000/api` |

---

## Tests

```bash
cd backend && pytest tests/ -v
```

Covers signup/login, duplicate email rejection, wrong password rejection, auth guards on all pricing endpoints, valid prediction round-trip, input validation, unknown prediction 404, and tenant data isolation.
