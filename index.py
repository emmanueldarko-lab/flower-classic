"""Iris Flower Classification - prediction API (FastAPI on Vercel). No authentication."""
import os
import traceback
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

MODEL_FILE = "best_iris_model.joblib"
HERE = Path(__file__).resolve().parent
CANDIDATES = [
    HERE / "models" / MODEL_FILE,
    Path.cwd() / "models" / MODEL_FILE,
    Path("/var/task/models") / MODEL_FILE,
]

app = FastAPI(title="Iris Classifier")
_bundle = None


def find_model():
    for path in CANDIDATES:
        if path.exists():
            return path
    raise FileNotFoundError(
        "Model file not found. Looked in: " + ", ".join(str(p) for p in CANDIDATES)
    )


def get_bundle():
    global _bundle
    if _bundle is None:
        model_path = find_model()
        loaded = joblib.load(model_path)
        required = {"model", "label_encoder", "features", "model_name"}
        if not isinstance(loaded, dict) or not required.issubset(loaded):
            raise ValueError("The model bundle is missing required entries.")
        _bundle = loaded
    return _bundle


# Same measurement ranges as the original desktop app (cm).
class Flower(BaseModel):
    sepal_length: float = Field(ge=4.3, le=7.9)
    sepal_width: float = Field(ge=2.0, le=4.4)
    petal_length: float = Field(ge=1.0, le=6.9)
    petal_width: float = Field(ge=0.1, le=2.5)


@app.get("/api/health")
def health():
    try:
        bundle = get_bundle()
        model_path = find_model()
        return {
            "status": "ok",
            "model": bundle["model_name"],
            "features": bundle["features"],
            "model_file": model_path.name,
            "model_bytes": model_path.stat().st_size,
        }
    except Exception as exc:
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "error": f"{type(exc).__name__}: {exc}",
                "trace": traceback.format_exc().splitlines()[-6:],
                "file": str(HERE),
                "cwd": os.getcwd(),
                "parent_contents": sorted(os.listdir(HERE.parent))[:40],
            },
        )


@app.post("/api/predict")
def predict(flower: Flower):
    bundle = get_bundle()
    features = bundle["features"]
    df = pd.DataFrame([flower.model_dump()], columns=features)
    encoded = bundle["model"].predict(df)
    species = str(bundle["label_encoder"].inverse_transform(encoded)[0])
    return {"species": species, "model": bundle["model_name"]}