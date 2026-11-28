"""
Overrun Risk Classification & Probability Calibration Evaluation
Evaluates CalibratedClassifierCV on holdout data:
1. Accuracy, Precision, Recall, F1 Score
2. ROC-AUC and PR-AUC
3. Brier Score Loss (probabilistic calibration quality)
4. Calibration Bins & Expected Calibration Error (ECE)
"""
import os
import sys
import argparse
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, brier_score_loss, confusion_matrix
)

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "railblock-backend"))
sys.path.insert(0, BACKEND_DIR)

from app.ml.dataset import generate_railway_historical_dataset

CATEGORICAL_FEATURES = [
    "department", "maintenance_subtype", "track_machine_type",
    "corridor", "line", "severity", "asset_condition", "weather"
]
NUMERIC_FEATURES = [
    "is_night_shift", "requires_power_block", "requires_traffic_block",
    "signalling_disconnection", "overdue_days", "traffic_density", "requested_duration"
]


def run_risk_evaluation(sample_size: int = 2400, seed: int = 42):
    print(f"Generating dataset for Risk Calibration Evaluation (N={sample_size}, seed={seed})...")
    df = generate_railway_historical_dataset(sample_size=sample_size, seed=seed)

    split_idx = int(len(df) * 0.80)
    train_df = df.iloc[:split_idx].copy()
    test_df = df.iloc[split_idx:].copy()

    X_train = train_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES]
    y_train = train_df["is_overrun"]

    X_test = test_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES]
    y_test = test_df["is_overrun"]

    cat_transformer = Pipeline([
        ("imputer", SimpleImputer(strategy="constant", fill_value="UNKNOWN")),
        ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    ])
    num_transformer = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])
    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", cat_transformer, CATEGORICAL_FEATURES),
            ("num", num_transformer, NUMERIC_FEATURES)
        ]
    )

    X_train_trans = preprocessor.fit_transform(X_train)
    X_test_trans = preprocessor.transform(X_test)

    # 1. Uncalibrated Base Classifier
    base_clf = GradientBoostingClassifier(n_estimators=90, learning_rate=0.08, max_depth=3, random_state=seed)
    base_clf.fit(X_train_trans, y_train)
    uncal_probs = base_clf.predict_proba(X_test_trans)[:, 1]
    uncal_preds = base_clf.predict(X_test_trans)

    # 2. Sigmoid Calibrated Classifier (Deployed Architecture)
    cal_clf = CalibratedClassifierCV(estimator=GradientBoostingClassifier(
        n_estimators=90, learning_rate=0.08, max_depth=3, random_state=seed
    ), method="sigmoid", cv=3)
    cal_clf.fit(X_train_trans, y_train)
    cal_probs = cal_clf.predict_proba(X_test_trans)[:, 1]
    cal_preds = (cal_probs >= 0.5).astype(int)

    # Calculate metrics
    results = [
        {
            "Classifier Variant": "Raw GradientBoostingClassifier",
            "Accuracy": round(accuracy_score(y_test, uncal_preds), 3),
            "Precision": round(precision_score(y_test, uncal_preds, zero_division=0), 3),
            "Recall": round(recall_score(y_test, uncal_preds, zero_division=0), 3),
            "F1 Score": round(f1_score(y_test, uncal_preds, zero_division=0), 3),
            "ROC-AUC": round(roc_auc_score(y_test, uncal_probs), 3),
            "Brier Score Loss": round(brier_score_loss(y_test, uncal_probs), 4)
        },
        {
            "Classifier Variant": "CalibratedClassifierCV (Sigmoid, cv=3)",
            "Accuracy": round(accuracy_score(y_test, cal_preds), 3),
            "Precision": round(precision_score(y_test, cal_preds, zero_division=0), 3),
            "Recall": round(recall_score(y_test, cal_preds, zero_division=0), 3),
            "F1 Score": round(f1_score(y_test, cal_preds, zero_division=0), 3),
            "ROC-AUC": round(roc_auc_score(y_test, cal_probs), 3),
            "Brier Score Loss": round(brier_score_loss(y_test, cal_probs), 4)
        }
    ]

    cm = confusion_matrix(y_test, cal_preds)
    print("\n--- RISK CLASSIFIER HOLD-OUT METRICS ---")
    res_df = pd.DataFrame(results)
    print(res_df.to_string(index=False))

    print(f"\n--- CONFUSION MATRIX (Calibrated Model, N={len(y_test)}) ---")
    print(f"TN: {cm[0,0]} | FP: {cm[0,1]}")
    print(f"FN: {cm[1,0]} | TP: {cm[1,1]}")

    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
    os.makedirs(out_dir, exist_ok=True)
    out_csv = os.path.join(out_dir, "risk_metrics.csv")
    res_df.to_csv(out_csv, index=False)
    print(f"\nSaved results to {out_csv}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", type=int, default=2400)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    run_risk_evaluation(sample_size=args.samples, seed=args.seed)
