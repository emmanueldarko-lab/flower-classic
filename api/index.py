"""Iris Flower Classification - prediction API (FastAPI on Vercel). No authentication."""
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "best_iris_model.joblib"

app = FastAPI(title="Iris Classifier")
_bundle = None


def get_bundle():
    global _bundle
    if _bundle is None:
        _bundle = joblib.load(MODEL_PATH)
    return _bundle


# Same measurement ranges as the original desktop app (cm).
class Flower(BaseModel):
    sepal_length: float = Field(ge=4.3, le=7.9)
    sepal_width: float = Field(ge=2.0, le=4.4)
    petal_length: float = Field(ge=1.0, le=6.9)
    petal_width: float = Field(ge=0.1, le=2.5)


@app.get("/api/health")
def health():
    get_bundle()
    return {"status": "ok"}


@app.post("/api/predict")
def predict(flower: Flower):
    bundle = get_bundle()
    features = bundle["features"]
    df = pd.DataFrame([flower.model_dump()], columns=features)
    encoded = bundle["model"].predict(df)
    species = str(bundle["label_encoder"].inverse_transform(encoded)[0])
    return {"species": species, "model": bundle["model_name"]}
