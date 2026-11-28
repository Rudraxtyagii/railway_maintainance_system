"""
Quantile Regression & Empirical P95 Buffer Coverage Evaluation
Tests whether the 95th-percentile quantile loss model achieves >=95% empirical holdout coverage:
1. Empirical Coverage %: percentage of holdout tasks where actual_duration <= predicted_p95
2. Pinball / Quantile Loss
3. Mean Recommended Buffer Minutes
4. Underestimation Rate %
5. Excess Buffer Margin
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
from sklearn.ensemble import GradientBoostingRegressor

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


def pinball_loss(y_true, y_pred, alpha=0.95):
    diff = y_true - y_pred
    return np.mean(np.maximum(alpha * diff, (alpha - 1.0) * diff))


def run_quantile_evaluation(sample_size: int = 2400, seed: int = 42):
    print(f"Generating dataset for Quantile P95 Evaluation (N={sample_size}, seed={seed})...")
    df = generate_railway_historical_dataset(sample_size=sample_size, seed=seed)

    split_idx = int(len(df) * 0.80)
    train_df = df.iloc[:split_idx].copy()
    test_df = df.iloc[split_idx:].copy()

    X_train = train_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES]
    y_train = train_df["actual_duration"]

    X_test = test_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES]
    y_test = test_df["actual_duration"]
    y_req = test_df["requested_duration"]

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

    # 1. Mean Duration Model
    mean_model = GradientBoostingRegressor(n_estimators=120, learning_rate=0.08, max_depth=4, random_state=seed)
    mean_model.fit(X_train_trans, y_train)
    pred_mean = mean_model.predict(X_test_trans)

    # 2. Quantile 95th Percentile Model
    p95_model = GradientBoostingRegressor(loss="quantile", alpha=0.95, n_estimators=100, learning_rate=0.08, max_depth=3, random_state=seed)
    p95_model.fit(X_train_trans, y_train)
    pred_p95 = p95_model.predict(X_test_trans)

    # Coverage metrics
    covered_p95 = (y_test.values <= pred_p95)
    empirical_coverage_p95 = np.mean(covered_p95) * 100.0

    covered_mean = (y_test.values <= pred_mean)
    empirical_coverage_mean = np.mean(covered_mean) * 100.0

    covered_req = (y_test.values <= y_req.values)
    empirical_coverage_req = np.mean(covered_req) * 100.0

    p_loss = pinball_loss(y_test.values, pred_p95, alpha=0.95)

    buffer_hours = np.maximum(0.0, pred_p95 - pred_mean)
    mean_buffer_minutes = np.mean(buffer_hours) * 60.0

    # Department breakdown
    dept_results = []
    for dept in test_df["department"].unique():
        mask = (test_df["department"] == dept).values
        cov_dept = np.mean(y_test.values[mask] <= pred_p95[mask]) * 100.0
        buf_dept = np.mean(buffer_hours[mask]) * 60.0
        dept_results.append({
            "Department": dept,
            "Sample Count": int(np.sum(mask)),
            "Empirical Coverage %": round(cov_dept, 2),
            "Mean Buffer (mins)": round(buf_dept, 1)
        })

    summary_results = [
        {
            "Metric": "Empirical Holdout Coverage (P95 Model)",
            "Value": f"{round(empirical_coverage_p95, 2)}%",
            "Target Guarantee": ">= 95.0%"
        },
        {
            "Metric": "Empirical Coverage (Mean Model)",
            "Value": f"{round(empirical_coverage_mean, 2)}%",
            "Target Guarantee": "~50.0%"
        },
        {
            "Metric": "Empirical Coverage (Raw Requested Duration)",
            "Value": f"{round(empirical_coverage_req, 2)}%",
            "Target Guarantee": "Uncertain"
        },
        {
            "Metric": "Pinball Loss (alpha=0.95)",
            "Value": f"{round(p_loss, 4)}",
            "Target Guarantee": "Minimized"
        },
        {
            "Metric": "Mean Dynamic Buffer Allocated",
            "Value": f"{round(mean_buffer_minutes, 1)} minutes",
            "Target Guarantee": "[15 - 45 mins]"
        },
        {
            "Metric": "Underestimation Frequency (P95 Breach Rate)",
            "Value": f"{round(100.0 - empirical_coverage_p95, 2)}%",
            "Target Guarantee": "<= 5.0%"
        }
    ]

    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
    os.makedirs(out_dir, exist_ok=True)
    out_csv = os.path.join(out_dir, "quantile_coverage.csv")
    dept_csv = os.path.join(out_dir, "quantile_by_department.csv")

    pd.DataFrame(summary_results).to_csv(out_csv, index=False)
    pd.DataFrame(dept_results).to_csv(dept_csv, index=False)

    print("\n--- QUANTILE REGRESSION P95 COVERAGE REPORT ---")
    print(pd.DataFrame(summary_results).to_string(index=False))
    print("\n--- COVERAGE BY RAILWAY DEPARTMENT ---")
    print(pd.DataFrame(dept_results).to_string(index=False))
    print(f"\nSaved results to {out_csv} and {dept_csv}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", type=int, default=2400)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    run_quantile_evaluation(sample_size=args.samples, seed=args.seed)
