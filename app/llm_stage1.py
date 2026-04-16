import os
import json
from typing import Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.schemas import ExtractedFeatures, ExtractionResult
from app.predictor import get_missing_required_fields


load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-3.1-flash-lite-preview"


BSMT_QUAL_MAP = {
    "poor": "Po",
    "po": "Po",
    "fair": "Fa",
    "fa": "Fa",
    "average": "TA",
    "typical": "TA",
    "ta": "TA",
    "good": "Gd",
    "gd": "Gd",
    "excellent": "Ex",
    "ex": "Ex",
    "none": None,
    "no basement": None,
}


def get_gemini_client() -> genai.Client:
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing from environment variables.")
    return genai.Client(api_key=GEMINI_API_KEY)


def normalize_bsmt_qual(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None

    cleaned = value.strip().lower()
    return BSMT_QUAL_MAP.get(cleaned, value)


def normalize_extracted_features(features: ExtractedFeatures) -> ExtractedFeatures:
    data = features.model_dump()

    data["BsmtQual"] = normalize_bsmt_qual(data.get("BsmtQual"))

    return ExtractedFeatures(**data)


class GeminiStage1Output(ExtractedFeatures):
    notes: Optional[str] = None


def build_stage1_prompt(user_query: str) -> str:
    return f"""
You are an information extraction system for a real-estate price prediction app.

Your job:
- Read the user's property description.
- Extract ONLY the following fields if they are explicitly stated or strongly implied.
- If a field is not available, return null for that field.
- Do NOT invent values.
- Keep units in square feet where relevant.
- Normalize basement quality to one of these exact values if possible:
  Po, Fa, TA, Gd, Ex
- If the user says "good basement", map to "Gd".
- If the user says "average basement" or "typical basement", map to "TA".
- If the user says "excellent basement", map to "Ex".
- If the user says "fair basement", map to "Fa".
- If the user says "poor basement", map to "Po".

Fields to extract:
- LotArea
- OverallQual
- YearBuilt
- YearRemodAdd
- BsmtFinSF1
- TotalBsmtSF
- 1stFlrSF (represented in schema as FirstFlrSF)
- GrLivArea
- FullBath
- GarageCars
- GarageArea
- BsmtQual

Important rules:
- Return structured data only.
- Do not add extra keys beyond the schema.
- If the user gives vague phrases like "big garage" or "nice house", do not convert them to exact numbers unless the value is clearly stated.
- If the user gives approximate numbers like "about 1800 sqft", extract the numeric value 1800.
- If the user mentions bathrooms without saying half/full, assume FullBath only if the wording clearly means full bathrooms.

User query:
{user_query}
""".strip()


def extract_features_from_query(user_query: str, prompt_version: str = "v1") -> ExtractionResult:
    client = get_gemini_client()
    prompt = build_stage1_prompt(user_query)

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=GeminiStage1Output,
            temperature=0,
        ),
    )

    parsed = response.parsed
    if parsed is None:
        raise ValueError("Gemini did not return parsed structured output.")

    raw_features = ExtractedFeatures(
        LotArea=parsed.LotArea,
        OverallQual=parsed.OverallQual,
        YearBuilt=parsed.YearBuilt,
        YearRemodAdd=parsed.YearRemodAdd,
        BsmtFinSF1=parsed.BsmtFinSF1,
        TotalBsmtSF=parsed.TotalBsmtSF,
        FirstFlrSF=parsed.FirstFlrSF,
        GrLivArea=parsed.GrLivArea,
        FullBath=parsed.FullBath,
        GarageCars=parsed.GarageCars,
        GarageArea=parsed.GarageArea,
        BsmtQual=parsed.BsmtQual,
    )

    normalized_features = normalize_extracted_features(raw_features)
    missing_fields = get_missing_required_fields(normalized_features)

    extracted_dict = normalized_features.model_dump(by_alias=True, exclude_none=True)
    extracted_fields = list(extracted_dict.keys())

    total_required = 12
    completeness_score = len(extracted_fields) / total_required

    return ExtractionResult(
        extracted_features=normalized_features,
        extracted_fields=extracted_fields,
        missing_fields=missing_fields,
        completeness_score=completeness_score,
        prompt_version=prompt_version,
        notes=parsed.notes,
    )


def extract_features_with_fallback(user_query: str, prompt_version: str = "v1") -> ExtractionResult:
    """
    Safe wrapper for API use.
    If Gemini fails, return an empty structured result instead of crashing the app.
    """
    try:
        return extract_features_from_query(user_query, prompt_version=prompt_version)
    except Exception as e:
        empty = ExtractedFeatures()
        missing_fields = get_missing_required_fields(empty)

        return ExtractionResult(
            extracted_features=empty,
            extracted_fields=[],
            missing_fields=missing_fields,
            completeness_score=0.0,
            prompt_version=prompt_version,
            notes=f"Stage 1 extraction fallback used: {str(e)}",
        )