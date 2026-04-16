from pathlib import Path
import joblib

# Path to your saved pipeline
MODEL_PATH = Path("models/house_price_final_pipeline.pkl")

_model = None  # cache


def load_model():
    global _model

    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(f"Model file not found at {MODEL_PATH}")

        print("Loading model...")
        _model = joblib.load(MODEL_PATH)
        print("Model loaded successfully.")

    return _model