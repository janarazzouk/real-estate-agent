import os
from typing import List, Literal, Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

from app.schemas import ExtractedFeatures, InterpretationResult


load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-2.5-flash-lite"

TRAINING_STATS = {
    "median_price": 160000.0,
    "typical_low": 129500.0,
    "typical_high": 213500.0,
}


class GeminiStage2Output(BaseModel):
    summary: str = Field(
        ...,
        description="A short, user-friendly explanation of the estimated price."
    )
    price_position: Literal["lower", "typical", "higher"] = Field(
        ...,
        description="Whether the estimated price seems lower, typical, or higher compared with similar homes."
    )
    drivers: List[str] = Field(
        ...,
        description="Short, user-friendly reasons that may influence the estimate."
    )
    caution: Optional[str] = Field(
        None,
        description="A short disclaimer or caveat."
    )


def get_gemini_client() -> genai.Client:
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing from environment variables.")
    return genai.Client(api_key=GEMINI_API_KEY)


def build_stage2_prompt(features: ExtractedFeatures, predicted_price: float) -> str:
    feature_data = features.model_dump(by_alias=True, exclude_none=True)

    return f"""
You are helping explain a house price estimate to a normal user.

Your tone:
- clear
- friendly
- non-technical
- natural
- slightly polished, but not robotic

Your job:
Given a predicted home price, some internal market reference numbers, and the home's extracted features,
write a simple explanation a normal home buyer or seller can understand.

Important instructions:
- The user should NOT see technical data science language.
- Do NOT mention words like "dataset", "median", "percentile", "training data", or "model".
- Instead of saying "above the dataset median", say things like:
  "This looks a bit higher than many similar homes."
- Instead of saying "within typical range", say:
  "This looks close to what many similar homes usually sell for."
- The summary should be 2 to 3 short sentences, not just 1 short sentence.
- The summary should mention the estimated price and briefly explain why the home may be priced this way.
- Drivers should be short, natural, and useful.
- Return 3 to 4 drivers when possible.
- Mention only the most relevant drivers.
- Do not invent feature values.
- Keep the wording user-friendly and a little more descriptive.

Internal reference numbers:
- predicted_price: {predicted_price}
- median_price: {TRAINING_STATS["median_price"]}
- typical_low: {TRAINING_STATS["typical_low"]}
- typical_high: {TRAINING_STATS["typical_high"]}

Extracted property features:
{feature_data}

Return:
- summary
- price_position: one of "lower", "typical", "higher"
- drivers
- caution

The caution should be short and natural, for example:
"This is only an estimate, so the final selling price may still vary."
""".strip()


def interpret_prediction_with_gemini(
    features: ExtractedFeatures,
    predicted_price: float,
) -> InterpretationResult:
    client = get_gemini_client()
    prompt = build_stage2_prompt(features, predicted_price)

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=GeminiStage2Output,
            temperature=0.3,
        ),
    )

    parsed = response.parsed
    if parsed is None:
        raise ValueError("Gemini did not return parsed structured output for Stage 2.")

    return InterpretationResult(
        summary=parsed.summary,
        price_position=parsed.price_position,
        drivers=parsed.drivers,
        caution=parsed.caution,
    )


def interpret_prediction_with_fallback(
    features: ExtractedFeatures,
    predicted_price: float,
) -> InterpretationResult:
    try:
        return interpret_prediction_with_gemini(features, predicted_price)
    except Exception:
        return InterpretationResult(
            summary=f"The estimated price for this home is about ${predicted_price:,.0f}.",
            price_position="typical",
            drivers=["The estimate is based on the details available about the home."],
            caution="This is only an estimate, so the final selling price may still vary."
        )