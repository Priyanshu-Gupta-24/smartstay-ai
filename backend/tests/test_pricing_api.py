"""
API tests covering auth flow, tenant isolation, and pricing validation.

Run with: pytest (from backend/), DATABASE_URL pointed at a test DB
(sqlite:///./test.db works since models use the cross-dialect `Uuid` type).
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

# Force lifespan startup (table creation) to run once for this test module.
with client:
    pass


def _signup(email="owner@test.in", password="supersecret123", name="Test Hotel", city="Mumbai"):
    return client.post(
        "/api/auth/signup",
        json={"name": name, "email": email, "password": password, "city": city},
    )


def _auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_signup_and_login():
    res = _signup(email="hotelA@test.in")
    assert res.status_code == 201
    body = res.json()
    assert "access_token" in body
    assert body["hotel"]["email"] == "hotelA@test.in"

    login_res = client.post(
        "/api/auth/login", json={"email": "hotelA@test.in", "password": "supersecret123"}
    )
    assert login_res.status_code == 200
    assert "access_token" in login_res.json()


def test_signup_duplicate_email_rejected():
    _signup(email="dupe@test.in")
    res = _signup(email="dupe@test.in")
    assert res.status_code == 409


def test_login_wrong_password_rejected():
    _signup(email="wrongpw@test.in", password="correctpassword1")
    res = client.post(
        "/api/auth/login", json={"email": "wrongpw@test.in", "password": "wrongpassword"}
    )
    assert res.status_code == 401


def test_predict_price_requires_auth():
    payload = {
        "occupancy_rate": 0.6,
        "month": 12,
        "is_weekend": True,
        "is_holiday": False,
        "local_event_score": 3.0,
        "competitor_price": 5000.0,
        "base_price": 4500.0,
        "duration_of_stay": 2,
        "num_guests": 2,
    }
    res = client.post("/api/predict-price", json=payload)
    assert res.status_code == 401


def test_predict_price_valid_payload():
    signup = _signup(email="predictor@test.in")
    token = signup.json()["access_token"]

    payload = {
        "occupancy_rate": 0.6,
        "month": 12,
        "is_weekend": True,
        "is_holiday": False,
        "local_event_score": 3.0,
        "competitor_price": 5000.0,
        "base_price": 4500.0,
        "duration_of_stay": 2,
        "num_guests": 2,
        "discount_pct": 10,
    }
    res = client.post("/api/predict-price", json=payload, headers=_auth_headers(token))
    assert res.status_code == 200
    body = res.json()
    assert body["predicted_price"] > 0
    assert body["final_price"] == round(body["predicted_price"] * 0.9, 2)
    assert "prediction_id" in body


def test_predict_price_rejects_invalid_occupancy():
    signup = _signup(email="invalidocc@test.in")
    token = signup.json()["access_token"]

    payload = {
        "occupancy_rate": 1.5,  # invalid: must be <= 1
        "month": 6,
        "is_weekend": True,
        "is_holiday": False,
        "local_event_score": 3.0,
        "competitor_price": 4000.0,
        "base_price": 3500.0,
        "duration_of_stay": 1,
        "num_guests": 1,
    }
    res = client.post("/api/predict-price", json=payload, headers=_auth_headers(token))
    assert res.status_code == 422


def test_predict_price_rejects_invalid_month():
    signup = _signup(email="invalidmonth@test.in")
    token = signup.json()["access_token"]

    payload = {
        "occupancy_rate": 0.5,
        "month": 13,  # invalid: not 1-12
        "is_weekend": False,
        "is_holiday": False,
        "local_event_score": 1.0,
        "competitor_price": 3000.0,
        "base_price": 2800.0,
        "duration_of_stay": 1,
        "num_guests": 1,
    }
    res = client.post("/api/predict-price", json=payload, headers=_auth_headers(token))
    assert res.status_code == 422


def test_explain_price_returns_404_for_unknown_prediction():
    signup = _signup(email="explainer@test.in")
    token = signup.json()["access_token"]

    fake_id = "00000000-0000-0000-0000-000000000000"
    res = client.post(
        "/api/explain-price", json={"prediction_id": fake_id}, headers=_auth_headers(token)
    )
    assert res.status_code == 404


def test_history_is_scoped_to_authenticated_hotel():
    # Hotel A creates a prediction
    signup_a = _signup(email="hotelA-history@test.in")
    token_a = signup_a.json()["access_token"]
    client.post(
        "/api/predict-price",
        json={
            "occupancy_rate": 0.7,
            "month": 1,
            "is_weekend": False,
            "is_holiday": False,
            "local_event_score": 2.0,
            "competitor_price": 3500.0,
            "base_price": 3200.0,
            "duration_of_stay": 1,
            "num_guests": 1,
        },
        headers=_auth_headers(token_a),
    )

    # Hotel B should see zero predictions, not Hotel A's
    signup_b = _signup(email="hotelB-history@test.in")
    token_b = signup_b.json()["access_token"]
    res_b = client.get("/api/history", headers=_auth_headers(token_b))
    assert res_b.status_code == 200
    assert res_b.json()["total"] == 0

    res_a = client.get("/api/history", headers=_auth_headers(token_a))
    assert res_a.json()["total"] >= 1


def test_history_requires_auth():
    res = client.get("/api/history")
    assert res.status_code == 401
