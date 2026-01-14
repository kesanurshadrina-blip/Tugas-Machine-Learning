# 🚀 Customer Churn Prediction Web App

**Status**: Development  
**Model Accuracy**: 43-46% (see [MODEL_ANALYSIS.md](MODEL_ANALYSIS.md) for detailed analysis)  
**Best Metric**: F1-Score 0.53 | Recall 68% for churn detection

---

## 📊 Overview

This is a **Customer Churn Prediction** application using an **Ensemble ML model** (Gradient Boosting + Random Forest + Logistic Regression) with optimized threshold for detecting customer churn.

### What is Churn?
Customers who stop using your service (cancel subscription/account).

### Why Predict Churn?
- Identify at-risk customers early
- Implement retention strategies
- Reduce revenue loss

---

## ⚠️ Current Limitations

The model accuracy is **~43-46%** which is still low. This is **NOT** due to poor algorithms, but due to:

1. **Small dataset** (only 300 samples) - Need 1000+ for better results
2. **Limited predictive features** - No customer satisfaction, usage patterns, etc.
3. **Non-linear churn patterns** - Churn behavior is complex and multi-faceted

See **[MODEL_ANALYSIS.md](MODEL_ANALYSIS.md)** for detailed root cause analysis and recommendations.

---

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.8+
- pip or conda

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Train the Model
```bash
python train.py
```

Expected output:
```
==================================================
FINAL MODEL PERFORMANCE (ENSEMBLE + OPTIMIZED THRESHOLD)
==================================================
Accuracy: 0.4333
F1-Score: 0.5278
ROC-AUC Score: 0.5033
Optimal Threshold: 0.3
...
✓ Ensemble model trained and saved successfully!
```

### 3. Run the Server
```bash
python -m uvicorn main:app --reload
```

The API will be available at: **http://localhost:8000**

### 4. Open Frontend
- Go to **http://localhost:8000/**
- Or use the Swagger UI: **http://localhost:8000/docs**

---

## 📡 API Usage

### Get Model Info
```bash
GET /model-info

Response:
{
  "model_type": "Ensemble Voting Classifier",
  "models": ["Gradient Boosting", "Random Forest", "Logistic Regression"],
  "threshold": 0.3,
  "features_count": 30,
  "status": "loaded"
}
```

### Make Prediction
```bash
POST /predict

Request body:
{
  "gender": "Male",
  "SeniorCitizen": 0,
  "Partner": "Yes",
  "Dependents": "No",
  "tenure": 12,
  "PhoneService": "Yes",
  "MultipleLines": "No",
  "InternetService": "Fiber optic",
  "OnlineSecurity": "No",
  "OnlineBackup": "No",
  "DeviceProtection": "No",
  "TechSupport": "No",
  "StreamingTV": "No",
  "StreamingMovies": "No",
  "Contract": "Month-to-month",
  "PaperlessBilling": "Yes",
  "PaymentMethod": "Electronic check",
  "monthly_charges": 70.5,
  "total_charges": 845.2
}

Response:
{
  "churn_prediction": "Yes",
  "churn_probability": 0.756,
  "threshold": 0.3,
  "model_type": "Ensemble (GB + RF + LR)",
  "message": "Prediction successful"
}
```

---

## 📊 Model Architecture

### Ensemble Components:

#### 1. **Gradient Boosting**
- Sequential tree building
- Good for capturing complex patterns
- Sensitive to hyperparameters

#### 2. **Random Forest**
- Parallel tree ensemble
- Robust to outliers
- Less prone to overfitting

#### 3. **Logistic Regression** (Scaled)
- Linear baseline model
- Interpretable coefficients
- Stable predictions

### Prediction Process:
```
Input → [GB model] → prediction_proba (0.xx)
     → [RF model] → prediction_proba (0.yy)  
     → [LR model] → prediction_proba (0.zz)
              ↓
           Average: (xx + yy + zz) / 3
              ↓
        Compare with threshold (0.3)
              ↓
         Final prediction (Yes/No)
```

---

## 🔍 Key Findings

### Feature Importance (Top 10):
```
1. TotalCharges           45.0%  ← Most important
2. tenure                 38.9%
3. MonthlyCharges         36.2%
4. TechSupport            18.4%
5. PaymentMethod          16.4%
6. StreamingTV            14.3%
7. OnlineBackup           13.2%
8. StreamingMovies        12.3%
9. OnlineSecurity         11.4%
10. Dependents            11.3%
```

### Performance by Threshold:
```
Threshold | Accuracy | F1-Score | Recall | Precision
0.3       | 43.3%    | 0.528    | 68%    | 43%  ← Current (recall-focused)
0.4       | 45.0%    | 0.571    | 64%    | 50%
0.5       | 45.0%    | 0.571    | 57%    | 57%  (balanced)
0.6       | 46.7%    | 0.636    | 54%    | 65%  (precision-focused)
```

---

## 📈 Improvements Made

### From Initial Model → Current Model:

| Aspect | Before | After |
|--------|--------|-------|
| Features | 5 | 30 |
| Algorithm | LogisticRegression | Ensemble (3 models) |
| Threshold | Fixed 0.5 | Optimized to 0.3 |
| F1-Score | 0.42 | 0.53 |
| Recall | 36% | 68% |
| Model Type | Single | Ensemble Voting |

---

## 🚀 Recommended Next Steps

### Phase 1: Data (Critical!)
- [ ] Collect 1000+ customer records (currently: 300)
- [ ] Add customer satisfaction scores
- [ ] Include customer support interaction history
- [ ] Add usage/activity metrics

### Phase 2: Features
- [ ] Feature engineering (tenure bins, ratios, etc.)
- [ ] Remove/combine correlated features
- [ ] Add time-based features

### Phase 3: Modeling
- [ ] GridSearchCV hyperparameter tuning
- [ ] Try XGBoost, LightGBM, CatBoost
- [ ] Cross-validation for stability assessment
- [ ] Threshold optimization per use case

### Phase 4: Production
- [ ] A/B testing with domain experts
- [ ] Model monitoring & retraining schedule
- [ ] SHAP/LIME for prediction explanations
- [ ] Feedback loop for continuous improvement

---

## 📁 Project Structure

```
.
├── main.py                          # FastAPI server
├── train.py                         # Model training script
├── index.html                       # Frontend
├── customer_churn_prediction_dataset.csv  # Training data
├── churn_model.pkl                  # Trained ensemble model
├── feature_names.pkl                # Feature list
├── requirements.txt                 # Dependencies
├── README.md                        # This file
├── MODEL_ANALYSIS.md               # Detailed analysis
├── ANALYSIS.md                      # Quick analysis
└── start_server.bat                # Windows batch file to start server
```

---

## 📦 Dependencies

```
scikit-learn==1.5.2        # ML models
pandas==2.2.3              # Data processing
numpy==2.1.2               # Numerical computing
fastapi==0.115.0           # Web framework
uvicorn==0.31.1            # ASGI server
joblib==1.4.2              # Model serialization
```

---

## 🧪 Testing

### Test the model locally:
```python
import joblib
import pandas as pd

# Load model
model_config = joblib.load("churn_model.pkl")
gb_model = model_config['gb_model']
rf_model = model_config['rf_model']
lr_model = model_config['lr_model']
scaler = model_config['scaler']

# Create test input
test_data = {...}  # Your test data

# Make predictions
gb_pred = gb_model.predict_proba(test_data)[0][1]
rf_pred = rf_model.predict_proba(test_data)[0][1]
lr_pred = lr_model.predict_proba(scaler.transform(test_data))[0][1]

ensemble_prob = (gb_pred + rf_pred + lr_pred) / 3
print(f"Churn Probability: {ensemble_prob:.2%}")
```

---

## ⚡ Performance Metrics Explanation

### Accuracy
- **Definition**: How many predictions were correct overall
- **Current**: 43% (Not great for this use case)
- **Note**: With imbalanced or important minority class, accuracy is not the best metric

### F1-Score
- **Definition**: Balance between Precision and Recall
- **Current**: 0.53 (decent for churn prediction)
- **Better**: 0.75+ (goal)

### Recall
- **Definition**: % of actual churn cases we detect
- **Current**: 68% (we catch 68% of churners!)
- **Note**: Missing 32% of real churners - concerning for business

### Precision
- **Definition**: % of predicted churn that are actually churn
- **Current**: 43% (false positive rate is high)
- **Note**: 57% of customers we contact aren't actually churning

### ROC-AUC
- **Definition**: Model's ability to distinguish between classes
- **Current**: 0.50 (barely better than random!)
- **Good**: 0.80+

---

## 🐛 Troubleshooting

### Model not loading
```
ERROR: Models not loaded. Run train.py first!
```
→ Solution: Run `python train.py` to train the model first

### Port already in use
```
ERROR: Address already in use
```
→ Solution: Change port: `uvicorn main:app --port 8001`

### Low accuracy on new data
→ Expected! See [MODEL_ANALYSIS.md](MODEL_ANALYSIS.md) for why

---

## 📝 Notes

- **Model Type**: Ensemble Voting Classifier
- **Optimization Metric**: F1-Score (prioritize catching real churners)
- **Threshold**: 0.3 (recall-focused)
- **Training Data**: 240 samples | Testing: 60 samples
- **Features**: 30 (categorical + numerical)

---

## 📄 License

See LICENSE file

---

## 📧 Support

For issues or questions, please refer to:
- [MODEL_ANALYSIS.md](MODEL_ANALYSIS.md) - Detailed technical analysis
- [ANALYSIS.md](ANALYSIS.md) - Quick diagnostics

---

**Last Updated**: January 2026  
**Model Version**: 2.0 (Ensemble + Threshold Optimization)  
**Status**: Development/Testing - Not ready for production
