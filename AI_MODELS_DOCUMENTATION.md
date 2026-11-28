# RAILBLOCK - AI Intelligence Suite & Research Model Documentation

**Project:** RAILBLOCK (SIH Problem Statement 26027)  
**Classification:** Research & Decision-Support Prototype (Academic Benchmark Edition)  
**Affiliation Disclaimer:** RAILBLOCK is a research and decision-support prototype developed for Smart India Hackathon PS 26027 to investigate automated railway maintenance block planning. It is NOT an official Ministry of Railways product, NOT a CRIS production deployment, and NOT certified for real railway track possession.  
**Document Revision:** 4.0 (Experimentally Validated & Reproducible Holdout Edition)

---

## 1. Executive Summary & AI System Architecture

RAILBLOCK investigates automated high-density corridor maintenance block scheduling under Indian Railways operational principles (G&SR 1976 Rule 15.06 and ACTM Vol II Chapter XVII). In railway operations, software algorithms **never grant autonomous track possession or traction de-energization**. Instead, the system functions as an **advisory decision-support prototype** that couples machine learning predictions with deterministic constraint satisfaction and independent schedule validation before presenting schedules for Section Controller review (Human-in-the-Loop - HITL).

The architecture consists of three analytical layers:
1. **Calibrated Gradient Boosting Suite (GBDT + Quantile P95 + CalibratedClassifierCV):** The primary production machine learning pipeline. Predicts maintenance execution duration, computes asymmetric P95 dynamic safety buffers, and outputs calibrated overrun probabilities.
2. **Deterministic Constraint-Satisfaction & Schedule Validation Engine:** Enforces 100% hard railway safety constraints (physical track line disjointness, 25kV traction power alignment, shared machinery exclusion, and 15-minute Working Time Table headway clearance).
3. **Domain Rulebook Reasoning Engine:** A deterministic statutory reasoning engine that checks applicable G&SR, ACTM, and IRPWM clauses and generates draft Form T/409 Caution Orders.

```
                    CORRIDOR REQUISITIONS & TIMETABLE WINDOWS
                                       │
            ┌──────────────────────────┴──────────────────────────┐
            ▼                                                     ▼
┌───────────────────────────────┐                     ┌───────────────────────────────┐
│     SYNTHETIC DATASET         │                     │   OPERATIONAL FEATURE VECTOR  │
│ Procedural generator (N=2400) │                     │ Dept, Subtype, Machine, Line, │
│ 4 High-Density Corridors      │                     │ Power/Traffic, Backlog, Dur.  │
└───────────────┬───────────────┘                     └───────────────┬───────────────┘
                │                                                     │
                ▼                                                     ▼
┌───────────────────────────────┐                     ┌───────────────────────────────┐
│  EXPERIMENT BENCHMARK SUITE   │                     │  GBDT PREDICTIVE PIPELINE     │
│  train_models.py (Baseline)   │                     │  1. Mean Duration GBR         │
│  evaluate_quantile.py (P95)   │                     │  2. Quantile GBR (alpha=0.95) │
│  benchmark_schedulers.py      │                     │  3. CalibratedClassifierCV    │
└───────────────┬───────────────┘                     └───────────────┬───────────────┘
                │                                                     │
                │                                                     │ Predicted Duration (h)
                │                                                     │ P95 Safety Buffer (mins)
                │                                                     │ Overrun Risk Probability
                │                                                     │
                └──────────────────────────┬──────────────────────────┘
                                           │
                                           ▼
                          ┌─────────────────────────────────┐
                          │  ML-ASSISTED GREEDY / CP-SAT    │
                          │  Constraint-Based Optimization  │
                          └────────────────┬────────────────┘
                                           │
                                           ▼
                          ┌─────────────────────────────────┐
                          │  INDEPENDENT SCHEDULE VALIDATOR │
                          │  ScheduleValidator (11 Rules)   │
                          │  Rejects Invalid Allocations    │
                          └────────────────┬────────────────┘
                                           │
                                           ▼
                          ┌─────────────────────────────────┐
                          │  SECTION CONTROLLER CONSOLE     │
                          │  Human-in-the-Loop Review Gate  │
                          │  Digital Approval / Rejection   │
                          └─────────────────────────────────┘
```

---

## 2. Dataset Documentation & Authenticity Declaration

> [!IMPORTANT]
> **Synthetic Data Disclosure:** All experimental datasets utilized in RAILBLOCK are procedurally generated synthetic benchmarks (`app/ml/dataset.py`). They are parameterized based on published Indian Railways operating rules, RDSO guidelines, and corridor characteristics, but they do NOT represent proprietary CRIS COA / FOIS operational data.

### 2.1 Dataset Inventory

| Dataset Identifier | Origin | Total Instances | Train Split (80%) | Holdout Test (20%) | Temporal Ordering |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Synthetic Corridor Dataset** | Procedural Generator (`dataset.py`) | 2,400 records | 1,920 records | 480 records | Chronological 80/20 Holdout |
| **Corridor Network Topology** | 12 Station Nodes (`graph_topology.py`) | 12 nodes, 15 edges | Fixed graph | Fixed graph | Static Spatial Adjacency |

### 2.2 Corridor Profiles Modeled (Synthetic Representation)
1. **NDLS-GZB (Northern Railway, Delhi Division):** Quadruple track, 25kV AC OHE, high passenger traffic density.
2. **DDU-PRYJ (North Central Railway, Prayagraj Division):** Triple track, heavy freight traffic density.
3. **BCT-ST (Western Railway, Mumbai Central Division):** Quadruple track, suburban and express mix.
4. **HWH-KGP (South Eastern Railway, Kharagpur Division):** Triple track, mixed traffic.

### 2.3 Feature Space
- **Categorical (One-Hot Encoded):** `department`, `maintenance_subtype`, `track_machine_type`, `corridor`, `line`, `severity`, `asset_condition`, `weather`.
- **Numerical (StandardScaler Normalized):** `is_night_shift`, `requires_power_block`, `requires_traffic_block`, `signalling_disconnection`, `overdue_days`, `traffic_density`, `requested_duration`.

---

## 3. Experimentally Verified Machine Learning Results

All performance figures below are derived from independent holdout testing (`research/experiments/run_all_experiments.py`) on 480 chronologically held-out synthetic test records.

### 3.1 Maintenance Duration Prediction (Regression)

| Model | MAE (hours) | RMSE (hours) | $R^2$ Score | Training Time (s) | Inference Latency (ms/sample) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Requested Duration Baseline** | 0.810 | 1.009 | 0.263 | 0.000 | 0.000 | Reproduced |
| **Linear Regression** | 0.146 | 0.184 | 0.975 | 0.020 | 0.0004 | Reproduced |
| **Ridge Regression ($\alpha=1.0$)** | 0.146 | 0.184 | 0.975 | 0.008 | 0.0004 | Reproduced |
| **Random Forest Regressor ($n=100$)** | 0.172 | 0.222 | 0.964 | 0.154 | 0.0305 | Reproduced |
| **Gradient Boosting Regressor (Deployed)** | **0.125** | **0.159** | **0.982** | 0.387 | 0.0039 | Reproduced |

*Key finding:* Gradient Boosting achieves the lowest MAE (7.5 minutes) and RMSE (9.5 minutes), significantly outperforming the naive requested duration baseline ($R^2 = 0.982$ vs $0.263$).

### 3.2 Quantile Regression & Empirical P95 Buffer Coverage

| Metric | Measured Value | Target Specification | Empirical Finding |
| :--- | :--- | :--- | :--- |
| **Holdout Coverage (P95 Model)** | **91.46%** | $\ge 95.0\%$ | 439 of 480 tasks completed within predicted upper bound |
| **Holdout Coverage (Mean Model)** | 51.88% | $\approx 50.0\%$ | Symmetric error distribution around the mean |
| **Holdout Coverage (Requested Duration)** | 27.29% | Baseline | Field tasks routinely exceed raw requested duration |
| **Pinball Loss ($\alpha=0.95$)** | **0.0243** | Minimized | Statistically calibrated asymmetric loss |
| **Mean Dynamic Buffer Allocated** | **19.8 minutes** | $10 - 60$ mins | Proportional to maintenance complexity |
| **P95 Breach Rate (Underestimation)** | **8.54%** | $\le 5.0\%$ | Modest coverage gap under heavy synthetic weather variance |

*Departmental Coverage Breakdown:*
- Operating: 97.92% coverage (mean buffer: 24.3 mins)
- Signal & Telecom: 94.26% coverage (mean buffer: 26.2 mins)
- Engineering (Civil): 89.81% coverage (mean buffer: 17.9 mins)
- Traction Distribution: 88.46% coverage (mean buffer: 14.9 mins)

### 3.3 Overrun Risk Classification & Probability Calibration

| Classifier Variant | Accuracy | Precision | Recall | F1 Score | ROC-AUC | Brier Score Loss | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Raw GradientBoostingClassifier** | 93.1% | 0.955 | 0.974 | 0.964 | 0.901 | 0.0486 | Reproduced |
| **CalibratedClassifierCV (Sigmoid, $cv=3$)** | **94.2%** | **0.945** | **0.996** | **0.970** | **0.914** | **0.0442** | Reproduced |

*Brier Score Improvement:* Sigmoid calibration reduces Brier score loss to 0.0442, producing reliable posterior probabilities for Section Controller risk transparency.

---

## 4. Status of Advanced AI Models

### 4.1 Spatio-Temporal Graph Neural Network (ST-GNN)
- **Status:** Custom NumPy Prototype (`app/ml/st_gnn/model.py`).
- **Implementation:** Custom matrix-multiplication spatial convolution ($\hat{\mathbf{A}} \mathbf{X} \mathbf{W}_s$) coupled with a temporal GRU cell and dual readout heads.
- **Clarification:** It is **NOT** built on PyTorch Geometric (PyG). The previously documented figures (97.25% accuracy, 38ms P95 latency) derived from unverified training log artifacts. Independent benchmarking of this network is documented in `research/RESEARCH_GAPS.md`.
- **Pipeline Role:** Advisory topological bottleneck evaluation via `/api/optimization/ml/stgnn/network-graph`.

### 4.2 LLaMA-3-8B & LoRA Fine-Tuning
- **Status:** Template-Based Domain Rulebook Reasoner (`app/ml/llama3_rulebook/rulebook_engine.py`).
- **Implementation:** Deterministic statutory logic tree matching defect types, departments, and corridors against G&SR 1976 and ACTM clauses.
- **Clarification:** The system does **NOT** run an active 8-billion parameter neural network or loaded LoRA GPU adapter in lightweight deployments. It uses rule-based templates for zero-hallucination statutory citation.

---

## 5. Model Governance & Decision Transparency

1. **Advisory Decision Support:** Model outputs are strictly advisory. The software provides predicted duration, estimated risk, and recommended buffer.
2. **Deterministic Constraint Dominance:** Independent validator rules (`ScheduleValidator`) strictly supersede ML predictions. If an ML planning window conflicts with a scheduled train path or exceeds window capacity, the request is rejected or rescheduled.
3. **Fallback Policy:** If ML inference fails or model artifacts are unavailable:
   - Status: `Unknown` risk.
   - Buffer: Documented conservative 15-minute fallback buffer.
   - Overrun Risk: `-1.0` sentinel (explicitly flagged in API responses).
   - Approval Gate: Flagged for mandatory manual review by Section Controller.
