# Iris Flower Classifier

This project uses a trained Support Vector Machine model to classify Iris flowers.

## Project layout

- `index.py` — FastAPI application and prediction endpoints
- `models/best_iris_model.joblib` — trained model bundle
- `public/index.html` — static frontend served by Vercel
- `requirements.txt` — Python dependencies
- `vercel.json` — includes the trained model in the Python function bundle

## API endpoints

- `GET /api/health` — confirms that the model can be found and loaded
- `POST /api/predict` — predicts a species from four measurements

Example JSON body:

```json
{
  "sepal_length": 5.1,
  "sepal_width": 3.5,
  "petal_length": 1.4,
  "petal_width": 0.2
}
```

## Run locally

```powershell
python -m pip install -r requirements.txt
python run_local.py
```

Open `http://127.0.0.1:8000`.

## Deploy to Vercel

Import the repository containing this project, or run `vercel --prod` from this directory.
The project uses the root-level `index.py` FastAPI entrypoint supported by Vercel.
