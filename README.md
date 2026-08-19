# NYC Room Type Predictor

A machine learning web app that predicts Airbnb room type (Entire Home/Apt, Private Room, or Shared Room) for New York City listings based on location, pricing, and host/availability features — with a class-by-class probability breakdown.

## 🔗 Live Demo

_(Add your deployment link here)_

## Features

- **FastAPI** backend with Pydantic-validated request schema
- Trained classification model pipeline served via `joblib`
- Returns predicted room type **and** the full probability distribution across all classes
- Custom dark-themed, animated frontend with a two-column layout — form on the left, live prediction result on the right
- Fully responsive UI

## Tech Stack

- **Backend:** Python, FastAPI, Pydantic, Uvicorn
- **ML:** scikit-learn (pipeline), pandas, joblib
- **Frontend:** HTML, CSS, JavaScript (vanilla)

## Project Structure

```
nyc_room_predictor/
├── main.py                # FastAPI app (API + frontend serving)
├── requirements.txt       # Python dependencies
├── Model_Pipeline.pkl     # Trained model pipeline
├── index.html             # Frontend UI
├── style.css              # Dark theme + animations
├── script.js               # Frontend logic (API calls, result rendering)
└── README.md
```

## Setup

1. Clone the repo:
   ```bash
   git clone <your-repo-url>
   cd nyc_room_predictor
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Place your trained model file (`Model_Pipeline.pkl`) in the project root.

4. Run the app:
   ```bash
   uvicorn main:app --reload
   ```

5. Open `http://127.0.0.1:8000/` in your browser.

## API Reference

### `GET /api`
Health check — returns a welcome message.

### `POST /predict`

Accepts a JSON payload describing a listing and returns the predicted room type with a full probability breakdown.

<details>
<summary>Request body fields</summary>

| Field | Type | Description |
|---|---|---|
| latitude | float | Latitude coordinate (-90 to 90) |
| longitude | float | Longitude coordinate (-180 to 180) |
| price | float | Price per night, must be positive |
| minimum_nights | int | Minimum nights required for booking |
| number_of_reviews | int | Total number of reviews |
| reviews_per_month | float | Average reviews per month |
| calculated_host_listings_count | int | Number of listings by this host |
| availability_365 | int | Days available out of 365 |
| neighbourhood_group | string | Borough (e.g. "Manhattan", "Brooklyn") |
| neighbourhood | string | Specific neighbourhood name |

</details>

**Example request:**
```json
{
  "latitude": 40.7128,
  "longitude": -74.0060,
  "price": 150,
  "minimum_nights": 3,
  "number_of_reviews": 25,
  "reviews_per_month": 1.5,
  "calculated_host_listings_count": 2,
  "availability_365": 180,
  "neighbourhood_group": "Manhattan",
  "neighbourhood": "Harlem"
}
```

**Example response:**
```json
{
  "Predicted_room_type": "Private room",
  "Probability": {
    "Private room": 0.72,
    "Entire home/apt": 0.15,
    "Shared room": 0.13
  }
}
```

## Model

Trained on NYC Airbnb listing data using a scikit-learn pipeline (preprocessing + classifier), exported with `joblib` as `Model_Pipeline.pkl`.

## Deployment

Can be deployed on platforms like [Render](https://render.com):

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`

## Disclaimer

This tool is for educational/demonstration purposes only.