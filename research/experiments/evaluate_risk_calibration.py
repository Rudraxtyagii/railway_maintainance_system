"""
Overrun Risk Classification & Probability Calibration Evaluation
Evaluates CalibratedClassifierCV on holdout data:
1. Accuracy, Balanced Accuracy, Precision, Recall, Specificity, F1 Score
2. ROC-AUC and Precision-Recall AUC (PR-AUC)
3. Brier Score Loss (probabilistic calibration quality)
4. Class Distribution & Confusion Matrix Analysis
5. Validation-Tuned Decision Threshold (Youden's J statistic)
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
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, brier_score_loss, confusion_matrix, roc_curve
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

    # 3-way split: 70% Train, 15% Validation (for threshold selection), 15% Test (final holdout)
    n = len(df)
    train_idx = int(n * 0.70)
    val_idx = int(n * 0.85)

    train_df = df.iloc[:train_idx].copy()
    val_df = df.iloc[train_idx:val_idx].copy()
    test_df = df.iloc[val_idx:].copy()

    X_train = train_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES]
    y_train = train_df["is_overrun"].values

    X_val = val_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES]
    y_val = val_df["is_overrun"].values

    X_test = test_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES]
    y_test = test_df["is_overrun"].values

    print(f"Dataset Split: Train={len(y_train)} (Positive: {np.mean(y_train)*100:.1f}%), "
          f"Val={len(y_val)} (Positive: {np.mean(y_val)*100:.1f}%), "
          f"Test={len(y_test)} (Positive: {np.mean(y_test)*100:.1f}%)")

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
    X_val_trans = preprocessor.transform(X_val)
    X_test_trans = preprocessor.transform(X_test)

    # 1. Uncalibrated Base Classifier
    base_clf = GradientBoostingClassifier(n_estimators=90, learning_rate=0.08, max_depth=3, random_state=seed)
    base_clf.fit(X_train_trans, y_train)
    uncal_probs = base_clf.predict_proba(X_test_trans)[:, 1]
    uncal_preds = (uncal_probs >= 0.5).astype(int)

    # 2. Sigmoid Calibrated Classifier (Deployed Architecture)
    cal_clf = CalibratedClassifierCV(estimator=GradientBoostingClassifier(
        n_estimators=90, learning_rate=0.08, max_depth=3, random_state=seed
    ), method="sigmoid", cv=3)
    cal_clf.fit(X_train_trans, y_train)
    cal_probs = cal_clf.predict_proba(X_test_trans)[:, 1]
    cal_preds = (cal_probs >= 0.5).astype(int)

    # 3. Validation-Tuned Threshold Classifier (Youden's J statistic on Val set)
    val_probs = cal_clf.predict_proba(X_val_trans)[:, 1]
    fpr, tpr, thresholds = roc_curve(y_val, val_probs)
    j_scores = tpr - fpr
    optimal_idx = np.argmax(j_scores)
    optimal_threshold = float(thresholds[optimal_idx])
    print(f"Optimal Decision Threshold (Youden's J on Validation): {optimal_threshold:.3f}")

    tuned_preds = (cal_probs >= optimal_threshold).astype(int)

    def calc_metrics(name, preds, probs):
        cm = confusion_matrix(y_test, preds)
        tn, fp, fn, tp = cm.ravel()
        spec = tn / (tn + fp) if (tn + fp) > 0 else 0.0
        return {
            "Classifier Variant": name,
            "Accuracy": round(accuracy_score(y_test, preds), 3),
            "Balanced Accuracy": round(balanced_accuracy_score(y_test, preds), 3),
            "Precision": round(precision_score(y_test, preds, zero_division=0), 3),
            "Recall (Sensitivity)": round(recall_score(y_test, preds, zero_division=0), 3),
            "Specificity": round(spec, 3),
            "F1 Score": round(f1_score(y_test, preds, zero_division=0), 3),
            "ROC-AUC": round(roc_auc_score(y_test, probs), 3),
            "PR-AUC": round(average_precision_score(y_test, probs), 3),
            "Brier Score Loss": round(brier_score_loss(y_test, probs), 4)
        }

    results = [
        calc_metrics("Raw GBDT (threshold=0.50)", uncal_preds, uncal_probs),
        calc_metrics("CalibratedClassifierCV (threshold=0.50)", cal_preds, cal_probs),
        calc_metrics(f"CalibratedClassifierCV (tuned threshold={optimal_threshold:.2f})", tuned_preds, cal_probs)
    ]

    res_df = pd.DataFrame(results)
    print("\n--- RISK CLASSIFIER HOLD-OUT METRICS (Untouched Test Set, N=360) ---")
    print(res_df.to_string(index=False))

    cm_tuned = confusion_matrix(y_test, tuned_preds)
    print(f"\n--- CONFUSION MATRIX (Calibrated + Tuned Threshold, N={len(y_test)}) ---")
    print(f"TN (Correct No-Overrun): {cm_tuned[0,0]} | FP (False Overrun Alarm): {cm_tuned[0,1]}")
    print(f"FN (Missed Overrun):      {cm_tuned[1,0]} | TP (Caught Overrun):        {cm_tuned[1,1]}")

    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
    os.makedirs(out_dir, exist_ok=True)
    out_csv = os.path.join(out_dir, "risk_metrics.csv")
    res_df.to_csv(out_csv, index=False)
    print(f"\nSaved results to {out_csv}")
    return res_df


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", type=int, default=2400)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    run_risk_evaluation(sample_size=args.samples, seed=args.seed)
