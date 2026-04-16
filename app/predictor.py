import numpy as np
import pandas as pd

from app.schemas import ExtractedFeatures
from app.model_loader import load_model


SCHEMA_TO_MODEL_COLUMNS = {
    "LotArea": "Lot Area",
    "OverallQual": "Overall Qual",
    "YearBuilt": "Year Built",
    "YearRemodAdd": "Year Remod/Add",
    "BsmtFinSF1": "BsmtFin SF 1",
    "TotalBsmtSF": "Total Bsmt SF",
    "FirstFlrSF": "1st Flr SF",
    "GrLivArea": "Gr Liv Area",
    "FullBath": "Full Bath",
    "GarageCars": "Garage Cars",
    "GarageArea": "Garage Area",
    "BsmtQual": "Bsmt Qual",
}

MODEL_FEATURES = list(SCHEMA_TO_MODEL_COLUMNS.values())


def get_missing_required_fields(features: ExtractedFeatures) -> list[str]:
    values = {
        "LotArea": features.LotArea,
        "OverallQual": features.OverallQual,
        "YearBuilt": features.YearBuilt,
        "YearRemodAdd": features.YearRemodAdd,
        "BsmtFinSF1": features.BsmtFinSF1,
        "TotalBsmtSF": features.TotalBsmtSF,
        "FirstFlrSF": features.FirstFlrSF,
        "GrLivArea": features.GrLivArea,
        "FullBath": features.FullBath,
        "GarageCars": features.GarageCars,
        "GarageArea": features.GarageArea,
        "BsmtQual": features.BsmtQual,
    }

    return [name for name, value in values.items() if value is None]


def features_to_dataframe(features: ExtractedFeatures) -> pd.DataFrame:
    row = {
        "Lot Area": features.LotArea,
        "Overall Qual": features.OverallQual,
        "Year Built": features.YearBuilt,
        "Year Remod/Add": features.YearRemodAdd,
        "BsmtFin SF 1": features.BsmtFinSF1,
        "Total Bsmt SF": features.TotalBsmtSF,
        "1st Flr SF": features.FirstFlrSF,
        "Gr Liv Area": features.GrLivArea,
        "Full Bath": features.FullBath,
        "Garage Cars": features.GarageCars,
        "Garage Area": features.GarageArea,
        "Bsmt Qual": features.BsmtQual,
    }

    return pd.DataFrame([row], columns=MODEL_FEATURES)


def predict_price(features: ExtractedFeatures) -> float:
    missing_fields = get_missing_required_fields(features)
    if missing_fields:
        raise ValueError(
            f"Cannot predict because required fields are missing: {missing_fields}"
        )

    model = load_model()
    X = features_to_dataframe(features)

    pred_log = model.predict(X)[0]
    pred_real = np.expm1(pred_log)

    return float(pred_real)