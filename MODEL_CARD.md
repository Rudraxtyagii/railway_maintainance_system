# Model Card: RAILBLOCK Predictive Maintenance Intelligence Suite

## 1. Model Details
- **Model Name:** RAILBLOCK Corridor Maintenance Predictive Intelligence Suite
- **Model Type:** Multi-Model Ensemble (GBDT Regressor + Quantile Regressor + Calibrated Classifier)
- **Framework:** scikit-learn (Python 3.11)
- **Artifact Path:** [`railblock-backend/app/ml/artifacts/railway_block_model_v3.joblib`](file:///Users/kakulrathi/SIH-FINAL/railway_maintainance_system/railblock-backend/app/ml/artifacts/railway_block_model_v3.joblib)
- **License:** Open Academic Prototype (SIH PS 26027)

## 2. Intended Use
- **Primary Use Case:** Decision support for Section Controllers and Divisional Railway Operating Managers during high-density corridor maintenance block scheduling.
- **Outputs Provided:**
  1. Mean expected execution duration ($\hat{D}$) in hours.
  2. 95th-percentile dynamic safety buffer ($\text{buf}_{P95}$) in minutes.
  3. Calibrated probability of block overrun ($P(\text{overrun} = 1)$).
- **Prohibited Use Case:** Autonomous track possession grants or automatic 25kV traction power block isolation without Section Controller review and Station Master private number exchange (G&SR 1976 Rule 15.06).

## 3. Training & Validation Setup
- **Dataset:** Synthetic High-Density Corridor Maintenance Benchmark ($N=2,400$ records, seed=42).
- **Validation Protocol:** Strict chronological 80/20 holdout ($N_{\text{train}}=1,920$, $N_{\text{test}}=480$).
- **Features (15 variables):** Department, maintenance subtype, on-track machinery type, corridor, line, severity, asset condition, weather, night shift, power block flag, traffic block flag, S&T disconnection flag, overdue days, traffic density, requested duration.

## 4. Evaluated Quantitative Performance

### A. Mean Duration Regressor (`GradientBoostingRegressor`)
- **MAE:** 0.125 hours (7.5 minutes)
- **RMSE:** 0.159 hours (9.5 minutes)
- **$R^2$ Score:** 0.982
- **Training Time:** 0.387 seconds
- **Inference Latency:** 0.0039 ms per task

### B. Quantile Safety Buffer Regressor (`loss='quantile'`, $\alpha=0.95$)
- **Empirical Holdout Coverage:** 91.46% (439 of 480 holdout tasks completed within predicted duration + buffer)
- **Pinball Loss ($\alpha=0.95$):** 0.0228
- **Mean Dynamic Buffer Allocated:** 20.0 minutes
- **Underestimation Frequency:** 8.54%

### C. Overrun Probability Classifier (`CalibratedClassifierCV`, Sigmoid)
- **Accuracy:** 94.2%
- **Precision:** 0.945
- **Recall:** 0.996
- **F1 Score:** 0.970
- **ROC-AUC:** 0.914
- **Brier Score Loss:** 0.0442 (calibrated probabilistic accuracy)

## 5. Model Failure & Fallback Policy
When inference fails due to missing features or corrupt input:
- **Duration:** Defaults to requested duration $\times 1.15$ (conservative estimate).
- **Buffer:** Fixed 15-minute standard conservative buffer.
- **Overrun Risk:** Flagged as `-1.0` sentinel (`Unknown` risk).
- **Governance Gate:** Automatically marked for mandatory Section Controller manual review.
