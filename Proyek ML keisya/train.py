import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score, confusion_matrix, f1_score
import joblib
import warnings
warnings.filterwarnings('ignore')

# =========================
# Load Dataset
# =========================
df = pd.read_csv("customer_churn_dataset-training-master.csv")

# =========================
# Data Cleaning & Preprocessing
# =========================
print("="*50)
print("DATA CLEANING")
print("="*50)

# Handle missing values
df = df.dropna()
print(f"Dataset shape after cleaning: {df.shape}")

# Encode Target (Churn is already numeric: 1.0 and 0.0)
y = df["Churn"].astype(int)

# Prepare features - drop CustomerID and Churn
df_processed = df.drop(columns=["CustomerID", "Churn"])
X = df_processed

# Encode Categorical Columns
categorical_cols = X.select_dtypes(include=['object']).columns.tolist()
X = pd.get_dummies(X, columns=categorical_cols, drop_first=True)

feature_names = X.columns.tolist()

print(f"Total features: {len(feature_names)}")
print(f"Target distribution:\n{y.value_counts()}\n")

# Sample untuk training yang lebih cepat (80K rows stratified)
from sklearn.model_selection import train_test_split
if len(X) > 80000:
    X_sample, _, y_sample, _ = train_test_split(
        X, y, train_size=80000, random_state=42, stratify=y
    )
else:
    X_sample, y_sample = X, y

print(f"Training set size: {len(X_sample)}")

# Train-Test Split
X_train, X_test, y_train, y_test = train_test_split(
    X_sample, y_sample, test_size=0.2, random_state=42, stratify=y_sample
)

# =========================
# Train Model with Gradient Boosting
# =========================
print("\n" + "="*50)
print("TRAINING ENSEMBLE MODELS...")
print("="*50)

gb_model = GradientBoostingClassifier(
    n_estimators=50,
    learning_rate=0.1,
    max_depth=5,
    min_samples_split=10,
    min_samples_leaf=5,
    subsample=0.8,
    random_state=42
)
gb_model.fit(X_train, y_train)
gb_pred_proba = gb_model.predict_proba(X_test)[:, 1]

# =========================
# Model 2: Random Forest
# =========================
rf_model = RandomForestClassifier(
    n_estimators=50,
    max_depth=10,
    min_samples_split=10,
    min_samples_leaf=5,
    random_state=42,
    n_jobs=-1
)
rf_model.fit(X_train, y_train)
rf_pred_proba = rf_model.predict_proba(X_test)[:, 1]

# =========================
# Model 3: Logistic Regression
# =========================
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

lr_model = LogisticRegression(
    max_iter=1000,
    class_weight='balanced',
    random_state=42
)
lr_model.fit(X_train_scaled, y_train)
lr_pred_proba = lr_model.predict_proba(X_test_scaled)[:, 1]

# =========================
# Ensemble Average Probability
# =========================
ensemble_pred_proba = (gb_pred_proba + rf_pred_proba + lr_pred_proba) / 3

# =========================
# Find Optimal Threshold
# =========================
print("\n" + "="*50)
print("FINDING OPTIMAL THRESHOLD")
print("="*50)

best_f1 = 0
best_threshold = 0.5
best_threshold_default = 0.5  # Default balanced threshold

for threshold in [0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7]:
    y_pred = (ensemble_pred_proba >= threshold).astype(int)
    f1 = f1_score(y_test, y_pred)
    
    if f1 > best_f1:
        best_f1 = f1
        best_threshold = threshold
    
    print(f"Threshold: {threshold} → F1-Score: {f1:.4f}")

# Use optimal threshold for best F1-Score
print(f"\n✓ Using Optimal Threshold: {best_threshold} (F1-Score: {best_f1:.4f})")

# Make final predictions with best threshold
y_pred_final = (ensemble_pred_proba >= best_threshold).astype(int)

# =========================
# Evaluation
# =========================
accuracy = accuracy_score(y_test, y_pred_final)
roc_auc = roc_auc_score(y_test, ensemble_pred_proba)
f1 = f1_score(y_test, y_pred_final)

print("\n" + "="*50)
print("FINAL MODEL PERFORMANCE (ENSEMBLE + OPTIMIZED THRESHOLD)")
print("="*50)
print(f"Accuracy: {accuracy:.4f}")
print(f"F1-Score: {f1:.4f}")
print(f"ROC-AUC Score: {roc_auc:.4f}")
print(f"Optimal Threshold: {best_threshold}")
print(f"\nConfusion Matrix:\n{confusion_matrix(y_test, y_pred_final)}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred_final, target_names=['No Churn', 'Churn']))

# =========================
# Compare Individual Models
# =========================
print("\n" + "="*50)
print("INDIVIDUAL MODEL COMPARISON")
print("="*50)

for name, pred_proba, model in [
    ('Gradient Boosting', gb_pred_proba, gb_model),
    ('Random Forest', rf_pred_proba, rf_model),
    ('Logistic Regression', lr_pred_proba, lr_model)
]:
    y_pred = (pred_proba >= best_threshold).astype(int)
    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    auc = roc_auc_score(y_test, pred_proba)
    print(f"{name:25} | Acc: {acc:.4f} | F1: {f1:.4f} | ROC-AUC: {auc:.4f}")

# =========================
# Feature Importance (Average from all models)
# =========================
print("\n" + "="*50)
print("FEATURE IMPORTANCE (AVERAGE FROM ALL MODELS)")
print("="*50)

gb_importance = gb_model.feature_importances_
rf_importance = rf_model.feature_importances_
lr_importance = np.abs(lr_model.coef_[0])
lr_importance = lr_importance / lr_importance.max()  # Normalize

avg_importance = (gb_importance + rf_importance + lr_importance) / 3

feature_importance = pd.DataFrame({
    'feature': feature_names,
    'importance': avg_importance
}).sort_values('importance', ascending=False)

print(feature_importance.head(10))

# =========================
# Save Model & Configuration
# =========================
model_config = {
    'gb_model': gb_model,
    'rf_model': rf_model,
    'lr_model': lr_model,
    'scaler': scaler,
    'threshold': best_threshold,
    'feature_names': feature_names
}

joblib.dump(model_config, "churn_model.pkl")
joblib.dump(feature_names, "feature_names.pkl")

print("\n✓ Ensemble model trained and saved successfully!")
print(f"✓ Threshold: {best_threshold}")
print(f"✓ Features: {len(feature_names)}")
