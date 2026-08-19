import logging
import os

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("nyc_room_predictor")

# ---------------------------------------------------------------------------
# Load the trained model pipeline
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "Model_Pipeline.pkl")

try:
    model = joblib.load(MODEL_PATH)
    logger.info("Model loaded successfully.")
except Exception as e:
    logger.error(f"Failed to load model: {e}")
    raise RuntimeError(f"Failed to load model: {e}")

COLUMNS = [
    "latitude", "longitude", "price", "minimum_nights",
    "number_of_reviews", "reviews_per_month",
    "calculated_host_listings_count", "availability_365",
    "neighbourhood_group", "neighbourhood",
]


# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------
class Features(BaseModel):
    latitude: float = Field(..., ge=-90, le=90, description="Latitude coordinate")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude coordinate")
    price: float = Field(..., gt=0, description="Price per night, must be positive")
    minimum_nights: int = Field(..., ge=1, le=365, description="Minimum nights required for booking")
    number_of_reviews: int = Field(..., ge=0, description="Total number of reviews")
    reviews_per_month: float = Field(..., ge=0, description="Average reviews per month")
    calculated_host_listings_count: int = Field(..., ge=0, description="Number of listings by this host")
    availability_365: int = Field(..., ge=0, le=365, description="Days available out of 365")
    neighbourhood_group: str = Field(..., min_length=1, description="Borough or neighbourhood group")
    neighbourhood: str = Field(..., min_length=1, description="Specific neighbourhood name")


class PredictionOutput(BaseModel):
    Predicted_room_type: str
    Probability: dict[str, float]


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
app = FastAPI(title="NYC Room Type Predictor")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_class=FileResponse)
def read_root():
    return FileResponse(os.path.join(BASE_DIR, "index.html"))


@app.get("/script.js", response_class=FileResponse)
def serve_script():
    return FileResponse(os.path.join(BASE_DIR, "script.js"))


@app.get("/style.css", response_class=FileResponse)
def serve_style():
    return FileResponse(os.path.join(BASE_DIR, "style.css"))


@app.get("/api")
def greet():
    return {"message": "Welcome to the NYC Room Type Predictor API"}


@app.post("/predict", response_model=PredictionOutput)
def predict(features: Features):
    logger.info(f"Received prediction request: {features.model_dump()}")

    row = pd.DataFrame([features.model_dump()], columns=COLUMNS)

    try:
        prediction = model.predict(row)
        probability = model.predict_proba(row)
    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {e}")

    # Map each class label to its predicted probability instead of a bare list,
    # so the response is self-explanatory without knowing the model's class order.
    class_probabilities = {
        str(cls): round(float(prob), 4)
        for cls, prob in zip(model.classes_, probability[0])
    }

    result = PredictionOutput(
        Predicted_room_type=str(prediction[0]),
        Probability=class_probabilities,
    )

    logger.info(f"Prediction result: {result}")
    return result