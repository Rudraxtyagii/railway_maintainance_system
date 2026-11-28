"""
Machine Learning Model Comparison Benchmark for Maintenance Duration Prediction
Evaluates models on identical chronological 80/20 train/test split:
1. Requested Duration Baseline (naive benchmark)
2. Linear Regression (standard baseline)
3. Random Forest Regressor
4. Gradient Boosting Regressor (deployed RAILBLOCK architecture)
"""
import os
import sys
import time
import argparse
from datetime import datetime
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

# Ensure railblock-backend is on python path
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


def run_model_comparison(sample_size: int = 2400, seed: int = 42):
    print(f"Generating synthetic railway maintenance dataset (N={sample_size}, seed={seed})...")
    df = generate_railway_historical_dataset(sample_size=sample_size, seed=seed)

    split_idx = int(len(df) * 0.80)
    train_df = df.iloc[:split_idx].copy()
    test_df = df.iloc[split_idx:].copy()

    X_train = train_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES]
    y_train = train_df["actual_duration"]

    X_test = test_df[CATEGORICAL_FEATURES + NUMERIC_FEATURES]
    y_test = test_df["actual_duration"]
    y_requested = test_df["requested_duration"]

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

    results = []

    # 1. Baseline: Requested Duration
    t0 = time.perf_counter()
    y_pred_base = y_requested.values
    base_lat = (time.perf_counter() - t0) * 1000 / len(y_test)
    results.append({
        "Model": "Requested Duration Baseline",
        "MAE (hours)": round(mean_absolute_error(y_test, y_pred_base), 3),
        "RMSE (hours)": round(root_mean_squared_error(y_test, y_pred_base), 3),
        "R2 Score": round(r2_score(y_test, y_pred_base), 3),
        "Training Time (s)": 0.0,
        "Inference Latency (ms/sample)": round(base_lat, 4)
    })

    # Models to test
    models = {
        "Linear Regression": LinearRegression(),
        "Ridge Regression (alpha=1.0)": Ridge(alpha=1.0),
        "Random Forest Regressor (n=100)": RandomForestRegressor(n_estimators=100, max_depth=6, random_state=seed, n_jobs=-1),
        "Gradient Boosting Regressor (deployed)": GradientBoostingRegressor(
            n_estimators=120, learning_rate=0.08, max_depth=4, subsample=0.85, random_state=seed
        )
    }

    for name, model in models.items():
        t_start_train = time.perf_counter()
        model.fit(X_train_trans, y_train)
        train_time = round(time.perf_counter() - t_start_train, 3)

        t_start_inf = time.perf_counter()
        y_pred = model.predict(X_test_trans)
        inf_latency = round((time.perf_counter() - t_start_inf) * 1000 / len(y_test), 4)

        results.append({
            "Model": name,
            "MAE (hours)": round(mean_absolute_error(y_test, y_pred), 3),
            "RMSE (hours)": round(root_mean_squared_error(y_test, y_pred), 3),
            "R2 Score": round(r2_score(y_test, y_pred), 3),
            "Training Time (s)": train_time,
            "Inference Latency (ms/sample)": inf_latency
        })

    res_df = pd.DataFrame(results)
    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
    os.makedirs(out_dir, exist_ok=True)
    out_csv = os.path.join(out_dir, "ml_metrics.csv")
    res_df.to_csv(out_csv, index=False)
    print("\n--- MODEL COMPARISON RESULTS ---")
    print(res_df.to_string(index=False))
    print(f"\nSaved results to {out_csv}")
    return res_df


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", type=int, default=2400)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    run_model_comparison(sample_size=args.samples, seed=args.seed)
