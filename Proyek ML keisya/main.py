from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
import joblib
import numpy as np

app = FastAPI()

# =========================
# CORS Configuration
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# Load Models & Configuration
# =========================
try:
    model_config = joblib.load("churn_model.pkl")
    gb_model = model_config['gb_model']
    rf_model = model_config['rf_model']
    lr_model = model_config['lr_model']
    scaler = model_config['scaler']
    THRESHOLD = model_config['threshold']
    feature_names = model_config['feature_names']
    models_loaded = True
    print("Models loaded successfully!")
except Exception as e:
    print(f"Warning: Could not load models: {e}")
    models_loaded = False
    THRESHOLD = 0.5
    gb_model = None
    rf_model = None
    lr_model = None
    scaler = None
    feature_names = []

# Build feature reference from training data
try:
    df = pd.read_csv("customer_churn_dataset-training-master.csv")
    df = df.dropna()
    y = df["Churn"].astype(int)
    df_processed = df.drop(columns=["CustomerID", "Churn"])
    X = df_processed
    categorical_cols = X.select_dtypes(include=['object']).columns.tolist()
    X = pd.get_dummies(X, columns=categorical_cols, drop_first=True)
    feature_names = X.columns.tolist()
    print("Feature reference loaded successfully!")
except Exception as e:
    print(f"Warning: Could not load feature reference: {e}")
    feature_names = []

# =========================
# Request Schema
# =========================
class ChurnInput(BaseModel):
    Age: int
    Gender: str
    Tenure: int
    Usage_Frequency: int
    Support_Calls: int
    Payment_Delay: int
    Subscription_Type: str
    Contract_Length: str
    Total_Spend: float
    Last_Interaction: int

# =========================
# Prediction Endpoint
# =========================
@app.post("/predict")
def predict_churn(data: ChurnInput):
    try:
        if not models_loaded:
            return {
                "error": "Models not loaded. Run train.py first!",
                "churn_prediction": "Unknown",
                "churn_probability": 0.0,
                "threshold": THRESHOLD
            }
        
        # Create input dataframe
        input_dict = {
            'Age': data.Age,
            'Gender': data.Gender,
            'Tenure': data.Tenure,
            'Usage Frequency': data.Usage_Frequency,
            'Support Calls': data.Support_Calls,
            'Payment Delay': data.Payment_Delay,
            'Subscription Type': data.Subscription_Type,
            'Contract Length': data.Contract_Length,
            'Total Spend': data.Total_Spend,
            'Last Interaction': data.Last_Interaction,
        }
        
        input_df = pd.DataFrame([input_dict])
        
        # Apply same categorical encoding
        categorical_cols_input = input_df.select_dtypes(include=['object']).columns.tolist()
        input_df = pd.get_dummies(input_df, columns=categorical_cols_input, drop_first=True)
        
        # Ensure all features match
        for col in feature_names:
            if col not in input_df.columns:
                input_df[col] = 0
        
        input_df = input_df[feature_names]
        
        # Get ensemble predictions
        gb_pred = gb_model.predict_proba(input_df)[0][1]
        rf_pred = rf_model.predict_proba(input_df)[0][1]
        
        # Scale for LR
        input_scaled = scaler.transform(input_df)
        lr_pred = lr_model.predict_proba(input_scaled)[0][1]
        
        # Ensemble average
        ensemble_probability = (gb_pred + rf_pred + lr_pred) / 3
        
        # Apply threshold
        prediction = 1 if ensemble_probability >= THRESHOLD else 0

        return {
            "churn_prediction": "Yes" if prediction == 1 else "No",
            "churn_probability": float(ensemble_probability),
            "threshold": float(THRESHOLD),
            "model_type": "Ensemble (GB + RF + LR)",
            "message": "Prediction successful"
        }
    except Exception as e:
        return {
            "error": str(e),
            "churn_prediction": "Unknown",
            "churn_probability": 0.0,
            "threshold": THRESHOLD
        }

# =========================
# Model Info Endpoint
# =========================
@app.get("/model-info")
def get_model_info():
    return {
        "model_type": "Ensemble Voting Classifier",
        "models": ["Gradient Boosting", "Random Forest", "Logistic Regression"],
        "threshold": float(THRESHOLD),
        "features_count": len(feature_names),
        "status": "loaded" if models_loaded else "not_loaded"
    }

# =========================
# Serve Frontend
# =========================
@app.get("/")
def serve_home():
    try:
        return FileResponse("index.html")
    except Exception as e:
        return {
            "error": f"Could not load index.html: {e}",
            "message": "Please check if index.html exists in the project root"
        }
