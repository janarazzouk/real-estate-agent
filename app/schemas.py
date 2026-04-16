from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field, ConfigDict


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=3, description="Natural-language property description")


class ExtractedFeatures(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    LotArea: Optional[float] = Field(None, ge=0)
    OverallQual: Optional[int] = Field(None, ge=1, le=10)
    YearBuilt: Optional[int] = Field(None, ge=1800, le=2100)
    YearRemodAdd: Optional[int] = Field(None, ge=1800, le=2100)
    BsmtFinSF1: Optional[float] = Field(None, ge=0)
    TotalBsmtSF: Optional[float] = Field(None, ge=0)
    FirstFlrSF: Optional[float] = Field(default=None, alias="1stFlrSF", ge=0)
    GrLivArea: Optional[float] = Field(None, ge=0)
    FullBath: Optional[int] = Field(None, ge=0, le=20)
    GarageCars: Optional[float] = Field(None, ge=0, le=10)
    GarageArea: Optional[float] = Field(None, ge=0)
    BsmtQual: Optional[Literal["Po", "Fa", "TA", "Gd", "Ex"]] = None


class ExtractionResult(BaseModel):
    extracted_features: ExtractedFeatures
    extracted_fields: List[str] = Field(default_factory=list)
    missing_fields: List[str] = Field(default_factory=list)
    completeness_score: float = Field(..., ge=0.0, le=1.0)
    prompt_version: str
    notes: Optional[str] = None


class PredictionResult(BaseModel):
    predicted_price: float
    currency: str = "USD"
    model_name: str
    used_features: Dict[str, Any]


class InterpretationResult(BaseModel):
    summary: str
    price_position: str
    drivers: List[str]
    caution: Optional[str] = None


class FinalResponse(BaseModel):
    status: Literal["success", "incomplete", "error"]
    extraction: ExtractionResult
    prediction: Optional[PredictionResult] = None
    interpretation: Optional[InterpretationResult] = None
    message: Optional[str] = None
