"""
Gemini explanation service.

Key design decision: we ask Gemini to return STRICT JSON, not a chat-style
paragraph. Reasons:
1. The frontend renders demand_drivers as a bulleted list and
   expected_revenue_impact_pct as a number in a chart tooltip — free text
   can't be reliably rendered.
2. It makes the LLM call testable: we can assert on JSON keys instead of
   fuzzy-matching prose.
3. It's the actual pattern used in production GenAI features (structured
   output / function-calling), not a toy chatbot integration — this is
   the detail that signals GenAI engineering maturity in an interview.

The prompt is grounded in the model's real feature importances (passed in
from MLService) so the LLM is explaining genuine model signal, not just
making plausible-sounding things up from the raw numbers alone.
"""

import calendar
import json
import re

from google import genai

from app.core.config import settings

EXPLANATION_PROMPT_TEMPLATE = """You are a hotel revenue management analyst in {country}. Given the inputs below, \
explain the price recommendation in STRICT JSON only — no markdown, no preamble. \
All prices are in {currency} ({currency_symbol}) — refer to them that way in your response, not in dollars.

Inputs:
- Base price: {currency_symbol}{base_price}
- Competitor price: {currency_symbol}{competitor_price}
- Predicted/recommended price (before any discount): {currency_symbol}{predicted_price}
- Occupancy rate: {occupancy_rate}
- Month: {month_name}
- Weekend: {is_weekend}
- Holiday: {is_holiday}
- Local event score (0-10): {local_event_score}
- Length of stay: {duration_of_stay} night(s)
- Number of guests: {num_guests}
- Promotional discount applied: {discount_pct}%
- Model's top feature importances (what drove this prediction): {top_features}

Return JSON with EXACTLY these keys:
{{
  "direction": "increase" | "decrease" | "no_change",
  "summary": "<2-3 sentence plain-English explanation, referencing {currency_symbol} amounts>",
  "demand_drivers": ["<driver 1>", "<driver 2>", "<driver 3>"],
  "expected_revenue_impact_pct": <number, estimated % revenue change vs base_price>,
  "recommendation": "<one concrete, actionable pricing recommendation>"
}}
"""


class GeminiService:
    def __init__(self):
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.model_name = settings.GEMINI_MODEL

    def _parse_json_response(self, raw_text: str) -> dict:
        # Gemini sometimes wraps JSON in ```json fences despite instructions —
        # strip defensively rather than trusting the prompt alone.
        cleaned = re.sub(r"^```json|```$", "", raw_text.strip(), flags=re.MULTILINE).strip()
        return json.loads(cleaned)

    def explain_price(
        self,
        base_price: float,
        competitor_price: float,
        predicted_price: float,
        occupancy_rate: float,
        month: int,
        is_weekend: bool,
        is_holiday: bool,
        local_event_score: float,
        duration_of_stay: int,
        num_guests: int,
        discount_pct: float,
        top_features: dict,
    ) -> dict:
        prompt = EXPLANATION_PROMPT_TEMPLATE.format(
            country=settings.COUNTRY,
            currency=settings.CURRENCY,
            currency_symbol=settings.CURRENCY_SYMBOL,
            base_price=base_price,
            competitor_price=competitor_price,
            predicted_price=predicted_price,
            occupancy_rate=occupancy_rate,
            month_name=calendar.month_name[month],
            is_weekend=is_weekend,
            is_holiday=is_holiday,
            local_event_score=local_event_score,
            duration_of_stay=duration_of_stay,
            num_guests=num_guests,
            discount_pct=discount_pct,
            top_features=top_features,
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            return self._parse_json_response(response.text)
        except (json.JSONDecodeError, ValueError) as e:
            # If Gemini returns malformed JSON, fail gracefully with a
            # deterministic fallback rather than crashing the request —
            # the price prediction already happened and shouldn't be
            # blocked by an LLM formatting hiccup.
            return self._fallback_explanation(predicted_price, base_price, str(e))
        except Exception as e:
            return self._fallback_explanation(predicted_price, base_price, str(e))

    @staticmethod
    def _fallback_explanation(predicted_price: float, base_price: float, error: str) -> dict:
        delta_pct = round((predicted_price - base_price) / base_price * 100, 2)
        direction = "increase" if delta_pct > 0 else "decrease" if delta_pct < 0 else "no_change"
        return {
            "direction": direction,
            "summary": (
                f"Recommended price is {abs(delta_pct)}% {'above' if delta_pct >= 0 else 'below'} "
                f"base price ({settings.CURRENCY_SYMBOL}{base_price:.0f}) based on model output. "
                f"(AI explanation unavailable: {error[:120]})"
            ),
            "demand_drivers": ["AI explanation temporarily unavailable"],
            "expected_revenue_impact_pct": delta_pct,
            "recommendation": "Review pricing manually; AI explanation service degraded.",
        }


gemini_service = GeminiService()
