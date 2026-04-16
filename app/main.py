from fastapi import FastAPI, HTTPException
from app.llm_stage2 import interpret_prediction_with_fallback

from app.schemas import (
    QueryRequest,
    FinalResponse,
    PredictionResult,
    InterpretationResult,
)
from app.model_loader import load_model
from app.llm_stage1 import extract_features_with_fallback
from app.predictor import predict_price


app = FastAPI(
    title="AI Real Estate Agent API",
    version="1.0.0"
)


@app.on_event("startup")
def startup_event():
    load_model()


@app.get("/")
def root():
    return {"message": "AI Real Estate Agent API is running"}


@app.post("/predict", response_model=FinalResponse)
def predict(request: QueryRequest):
    try:
        extraction = extract_features_with_fallback(
            request.query,
            prompt_version="v1"
        )

        if extraction.missing_fields:
            return FinalResponse(
                status="incomplete",
                extraction=extraction,
                prediction=None,
                interpretation=None,
                message="More information is needed before prediction can run."
            )

        predicted_price = predict_price(extraction.extracted_features)

        prediction = PredictionResult(
            predicted_price=predicted_price,
            model_name="house_price_pipeline_12_features",
            used_features=extraction.extracted_features.model_dump(by_alias=True)
        )

        interpretation = interpret_prediction_with_fallback(
            extraction.extracted_features,
            predicted_price
        )

        return FinalResponse(
            status="success",
            extraction=extraction,
            prediction=prediction,
            interpretation=interpretation,
            message="Prediction completed successfully."
        )

    except FileNotFoundError as e:
        raise HTTPException(status_code=500, detail=str(e))

    except Exception as e:
        return FinalResponse(
            status="error",
            extraction=extract_features_with_fallback(request.query, prompt_version="v1"),
            prediction=None,
            interpretation=None,
            message=f"Something went wrong: {str(e)}"
        )