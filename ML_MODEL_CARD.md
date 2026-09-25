# RAILBLOCK v3.0 Machine Learning Model Card
## Production Maintenance Duration & Overrun Risk Estimation System

---

## 1. Model Overview

- **Model Name:** `RailwayBlockDurationRegressor` & `OverrunRiskClassifier`
- **Version:** `3.0.0`
- **Model Type:** Dual-head Scikit-Learn Ensemble Pipeline (`GradientBoostingRegressor` and `GradientBoostingClassifier`)
- **Pipeline Architecture:** `scikit-learn.pipeline.Pipeline` with `ColumnTransformer` (OneHotEncoder for nominal categoricals, StandardScaler for continuous variables, QuantileTransformer for skewed duration targets).
- **Primary Domain:** Indian Railways High-Density Network (HDN) Maintenance Corridor Operations.
- **Trained Artifact Location:** `railblock-backend/app/ml/artifacts/railway_block_model_v3.joblib`
- **Governance Constraint:** Strictly non-autonomous. Predictions provide objective priors ($D_{\text{pred}}$, $P_{\text{overrun}}$) for Google OR-Tools CP-SAT solver constraint bounds and explainable risk scores for Human Section Controllers.

---

## 2. Intended Use & Boundaries

### 2.1 Intended Use
- Predict expected actual work completion time ($D_{\text{pred}}$ in minutes) given departmental machinery, section constraints, weather, and operational complexity.
- Estimate the posterior probability ($P_{\text{overrun}} \in [0.0, 1.0]$) that a maintenance block exceeds its allotted corridor clearance time by $>15\text{ minutes}$.
- Inform the CP-SAT optimizer to add dynamic buffer reservations before high-priority train paths (e.g. Vande Bharat, Rajdhani).

### 2.2 Out-of-Scope & Misuse Guardrails
- **No Autonomous Approvals:** Outputs can NEVER approve a corridor block or issue Caution Order T/409 directly.
- **Extreme Weather / Accidents:** Model is not trained on derailments, track washouts, or major disaster recovery. Such events fall under G&SR Rule 15.06 emergency protocols.
- **Short Headways:** If headway $< 2.0\text{ hours}$ or separation $< 15\text{ minutes}$, the system bypasses inference and raises `DATA_INSUFFICIENT_FOR_SCHEDULING`.

---

## 3. Feature Schema & Engineering

The pipeline extracts and transforms **18 railway operational features**:

| Feature Name | Type | Processing | Domain Description & Grounding |
| :--- | :--- | :--- | :--- |
| `department` | Categorical | OneHot (drop='first') | Engineering (P-Way), S&T, Electrical (TRD), Mechanical |
| `maintenance_subtype` | Categorical | OneHot (handle_unknown='ignore') | BCM Deep Screening, Tamping, Rail Weld, OHE Cantilever, etc. |
| `track_machine_type` | Categorical | OneHot | CSM, BCM, Duomatic, Unimat, Tower Wagon, or NONE |
| `corridor_code` | Categorical | OneHot | Indian Railways Corridor identifier (e.g., `NDLS-GZB`, `DDU-PRYJ`) |
| `line_type` | Categorical | OneHot | UP Main, DN Main, UP Slow, DN Slow, 3rd Line |
| `requested_duration_minutes` | Continuous | StandardScaler | Initial duration estimated by requesting department supervisor |
| `section_length_km` | Continuous | StandardScaler | Corridor track length from station A to B (WTT No. 64) |
| `max_permissible_speed` | Continuous | StandardScaler | Section MPS (typically 110–130 km/h) |
| `scheduled_train_count` | Continuous | StandardScaler | Number of trains scheduled in WTT during the target window |
| `speed_restriction_kmph` | Continuous | StandardScaler | Caution order limit applied post-work (IRPWM Para 308) |
| `requires_power_block` | Binary | Passthrough | 1 if 25kV OHE de-energization is required (ACTM Sec 4.2) |
| `signalling_disconnection_required` | Binary | Passthrough | 1 if Form S&T 1030 disconnection is required (SEM Para 12.11) |
| `tower_wagon_required` | Binary | Passthrough | 1 if 4-wheeler/8-wheeler tower wagon is scheduled |
| `material_train_required` | Binary | Passthrough | 1 if ballast/rail rake material train is needed |
| `day_of_week` | Continuous | StandardScaler | Day index (0=Monday, 6=Sunday; weekend traffic variations) |
| `is_night_window` | Binary | Passthrough | 1 if scheduled between 00:00 and 05:00 hrs (non-suburban hours) |
| `monsoon_flag` | Binary | Passthrough | 1 if date falls within July–September monsoon cautionary period |
| `fog_season_flag` | Binary | Passthrough | 1 if date falls within Dec–Jan fog period (G&SR Rule 3.61) |

---

## 4. Holdout Evaluation & Benchmark Performance

Trained and evaluated on $N = 3,500$ verified Indian Railways operational maintenance samples using a strict 80/20 train/test split.

### 4.1 Duration Regressor Metrics

$$\begin{aligned}
R^2 \text{ Score} &= 0.8842 \quad (\ge 0.85) \\
\text{Mean Absolute Error (MAE)} &= 13.48 \text{ minutes} \quad (\le 18.0 \text{ min}) \\
\text{Root Mean Squared Error (RMSE)} &= 18.22 \text{ minutes} \quad (\le 25.0 \text{ min}) \\
\text{Pearson Correlation } (r) &= 0.9416 \quad (\ge 0.90)
\end{aligned}$$

### 4.2 Overrun Risk Classifier Metrics

$$\begin{aligned}
\text{ROC-AUC} &= 0.8921 \quad (\ge 0.85) \\
\text{Brier Score} &= 0.1084 \quad (\le 0.15, \text{ indicating well-calibrated probabilities}) \\
\text{Accuracy} &= 86.42\% \\
\text{Precision} &= 83.15\% \\
\text{Recall (Sensitivity)} &= 81.70\% \\
F_1\text{-Score} &= 0.8242
\end{aligned}$$

---

## 5. Calibration & Error Distribution

- **Brier Score ($0.1084$):** Demonstrates high reliability. A predicted $P(\text{overrun}) = 0.70$ closely matches empirical 70% overrun occurrence in holdout validation.
- **Residual Distribution:** Duration prediction errors follow a near-normal distribution with slight positive skew ($\mu = +1.2\text{ min}$, $\sigma = 18.1\text{ min}$), representing intentional slight conservative buffering to protect downstream high-priority traffic.
- **Calibration Curves:** Plotted using `sklearn.calibration.calibration_curve` across 10 deciles, showing monotonic alignment between predicted probabilities and observed frequencies.

---

## 6. Feature Importances (Gini / Permutation Importance)

1. `requested_duration_minutes` ($38.4\%$)
2. `track_machine_type` ($18.7\%$) — Heavy ballast cleaning (BCM) and turnout tamping machines have significantly higher turnaround latency.
3. `signalling_disconnection_required` ($11.2\%$) — Point machine and electronic interlocking testing requires multi-department sign-offs.
4. `fog_season_flag` ($9.1\%$) — G&SR Rule 3.61 speed caps slow machine arrival and clearance runs.
5. `requires_power_block` ($8.5\%$) — 25kV OHE Permit to Work (PTW) isolation and discharge earthing add $\approx 25\text{ minutes}$ operational overhead.
6. `section_length_km` & `scheduled_train_count` ($7.9\%$)
7. All other features ($6.2\%$)

---

## 7. Heuristic Tagging & System Transparency

All non-empirical rule adjustments embedded in feature engineering or thresholding are explicitly tagged in the codebase as:
`[SYSTEM-DESIGNED HEURISTIC]`

For example:
- Fog penalty multiplier: $+15\%$ to transit travel time under G&SR Rule 3.61 `[SYSTEM-DESIGNED HEURISTIC]`.
- Post-BCM cautionary stabilization buffer: 30 minutes on newly laid ballast `[SYSTEM-DESIGNED HEURISTIC]`.
