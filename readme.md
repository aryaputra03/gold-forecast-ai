# 🪙 Gold Price Forecasting AI — TS Inference Engine

> An end-to-end Machine Learning system for forecasting gold prices using Time Series modeling.

## Summary

This project builds a complete pipeline to forecast gold prices up to 365 days ahead. In addition to time series models (ARIMA & SARIMA), the project includes an API (FastAPI), an interactive dashboard (Streamlit), and storage for historical prices and prediction logs in PostgreSQL (Supabase).

---

## ✨ Key Features

* **AI Forecasting**: Forecast gold prices up to 365 days ahead with confidence intervals (lower/upper bounds).
* **Model Comparison**: Supports ARIMA and SARIMA models, selectable dynamically via the UI/API.
* **Model Evaluation Metrics**: Displays evaluation metrics such as MAPE, AIC, and BIC.
* **REST API & Database**: FastAPI backend integrated with PostgreSQL for storing historical prices and prediction logs.
* **Interactive Dashboard**: Visualizations built with Streamlit and Plotly.

---

## 🛠️ Technologies Used

* **Data Science & ML:** Python, Pandas, NumPy, Statsmodels (ARIMA/SARIMA), Jupyter Notebook
* **Backend & API:** FastAPI, Pydantic, Uvicorn
* **Database & ORM:** PostgreSQL (Supabase), SQLAlchemy, psycopg2
* **Frontend:** Streamlit, Plotly
* **Testing:** pytest

---

## 📂 Project Structure

```
ts-inference-engine/
├── api/                # FastAPI endpoints (main.py, schemas.py)
├── artifacts/          # Trained model files (.pkl)
├── config/             # System configuration (settings.py)
├── dashboard/          # Streamlit frontend (app.py)
├── notebook/           # Data exploration & model training (main.ipynb)
├── scripts/            # Helper scripts such as initial data import
├── src/                # Core logic (Predictor, Loader, Database, CRUD, Utils)
├── tests/              # Automated tests (pytest)
├── .env                # Database credentials & configuration (do NOT commit)
├── .gitignore          # Files to ignore in Git
└── requirements.txt    # Project dependencies
```

---

## 🚀 Installation & Usage

### 1. Prerequisites

* Python 3.11 or newer
* Virtual environment is recommended

```bash
# Create a virtual environment
python -m venv venv

# Activate venv (Windows)
venv\Scripts\activate

# Activate venv (Mac/Linux)
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Variables (`.env`)

Create a `.env` file in the project root and populate the following variables (replace placeholders with your credentials):

```
DATABASE_URL=postgresql://postgres:[YOUR-PASSWORD]@db.[YOUR-PROJECT-REF].supabase.co:5432/postgres

Arya_TS_Project="Gold Price Forecasting API"
HOST=0.0.0.0
PORT=8000
DEBUG_MODE=True
```

> **Note:** Do not commit the `.env` file to the repository.

### 4. Running the Application

The project has two components that should run simultaneously: the Backend (FastAPI) and the Dashboard (Streamlit). Open two separate terminals.

**Terminal 1 — Backend (FastAPI)**

```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

* API will be available at: `http://localhost:8000`
* Swagger UI (API docs): `http://localhost:8000/docs`

**Terminal 2 — Dashboard (Streamlit)**

```bash
streamlit run dashboard/app.py
```

* The dashboard typically opens at: `http://localhost:8501`

---

## 🧪 Testing

Run automated tests with pytest:

```bash
pytest tests/ -v
```

---

## 📡 Main API Endpoints

* `GET /` : Health check
* `GET /prices` : Retrieve historical price data
* `GET /model-info/{model_type}` : Get model evaluation statistics (MAPE, AIC, BIC)
* `POST /predict` : Request price forecasts for a given horizon and model type

> Each endpoint should be documented in detail in the `api/` folder (schemas, example requests/responses).

---

## 🧭 Short Workflow

1. Data collection & preprocessing
2. Model experiments (ARIMA/SARIMA) in `notebook/`
3. Save trained models to `artifacts/`
4. Implement inference logic in `src/` (Predictor)
5. Create FastAPI endpoints for inference & logging
6. Build Streamlit dashboard for monitoring & manual forecasting
7. Testing & deployment

---

## 🔒 Security & Best Practices

* Store credentials in `.env` and use `st.secrets` for Streamlit when applicable
* Avoid committing sensitive model artifacts unless necessary
* Use database migrations and role-based access when deploying to production

---

## 📦 Deployment (Brief)

* Containerize the application using Docker
* Deploy the backend to a VPS/Cloud provider (DigitalOcean, AWS, GCP)
* Deploy the dashboard to Streamlit Cloud or a VPS
* Use a managed Postgres service (Supabase) for convenience

---

## 📄 Contribution

Contributions are welcome. Please open a PR against the `develop` branch and follow the testing pipeline (pytest).

---

## 📜 License

Specify a project license (e.g., MIT) in a `LICENSE` file.

---

If you want, I can also:

* Create a Streamlit `app.py` template for the dashboard
* Generate a FastAPI `api/main.py` skeleton
* Produce an initial `requirements.txt` file
