# RAILBLOCK: Risk-Aware Railway Maintenance Block Planning

**SIH Problem Statement:** PS 26027  
**Classification:** Research & Decision-Support Prototype (Academic Benchmark Edition)  
**Affiliation Disclaimer:** RAILBLOCK is a research and decision-support prototype developed for Smart India Hackathon PS 26027 to investigate automated railway maintenance block planning. It is NOT an official Ministry of Railways product, NOT a CRIS production deployment, and NOT certified for real railway track possession.  

---

## 1. Overview

High-Density Network (HDN) railway trunks in India operate at over 140% line capacity utilization, creating intense operational friction between high-speed passenger services (Vande Bharat, Rajdhani, express rakes) and critical track maintenance possessions. 

**RAILBLOCK** investigates a hybrid approach coupling:
1. **Machine Learning Predictive Intelligence:** Gradient-Boosted Decision Trees (GBDT) and Quantile Regression ($\alpha=0.95$) predicting maintenance execution duration, dynamic safety buffers, and overrun probability.
2. **Deterministic Constraint-Based Scheduling:** Multi-pass greedy heuristic and exact Google OR-Tools CP-SAT algorithms enforcing track line disjointness, 25kV traction power isolation, and 15-minute headway clearance.
3. **Independent Schedule Validation:** An independent post-scheduler verification engine (`ScheduleValidator`) that checks 11 railway operational safety constraints before presenting proposals for Section Controller review (Human-in-the-Loop - HITL).

---

## 2. Key Verified Research Results

All metrics below are derived from reproducible holdout evaluations on 480 chronologically held-out records (`research/experiments/run_all_experiments.py`):

| Evaluation Domain | Metric | Baseline Result | RAILBLOCK Result | Impact |
| :--- | :--- | :--- | :--- | :--- |
| **Duration Estimation** | Mean Absolute Error (MAE) | 0.810 hours (48.6m) | **0.125 hours (7.5m)** | 84.6% error reduction ($R^2 = 0.982$) |
| **Safety Buffer Coverage** | Empirical P95 Holdout Coverage | 3.96% (Raw duration) | **91.46% Coverage** | Quantile buffer absorbs execution delay |
| **Overrun Probability** | Brier Score Loss | 0.0486 (Raw GBDT) | **0.0442 (Calibrated)** | Reliable probabilistic risk transparency |
| **Downtime Optimization** | Shadow Bundling Savings | 0.00 hours | **56.47 hours saved** | Multi-department co-working consolidation |
| **Scheduler Scalability** | Throughput across 2,000 tasks | N/A | **140.7 requests/sec** | Sub-linear scaling via corridor clustering |
| **Traffic Delay Impact** | Simulated Train Delay Cascade | 15.0 mins/train | **3.3 mins/train** | **78.2% delay reduction** via P95 buffers |

---

## 3. Repository Architecture

```
railway_maintainance_system/
├── railblock-backend/            # FastAPI backend application
│   ├── app/
│   │   ├── routers/             # API endpoints (optimization, tasks, conflicts, hitl)
│   │   ├── services/            # schedule_validator.py, cpsat_solver.py, scalable_scheduler.py
│   │   ├── ml/                  # pipeline.py, dataset.py, dual_model_service.py
│   │   ├── domain/              # timetable.py, railway_registry.py
│   │   └── models.py            # Pydantic schemas & db_models.py
│   └── requirements.txt
├── SIH-Frontend/                 # React 19 / Vite SPA dashboard
├── research/
│   ├── experiments/             # Reproducible research benchmark scripts
│   │   ├── train_models.py
│   │   ├── evaluate_quantile_coverage.py
│   │   ├── evaluate_risk_calibration.py
│   │   ├── benchmark_schedulers.py
│   │   ├── ablation_study.py
│   │   ├── scalability_test.py
│   │   ├── railway_simulation.py
│   │   ├── generate_figures.py
│   │   └── run_all_experiments.py
│   ├── results/                 # Raw experimental metrics (CSV)
│   ├── figures/                 # High-resolution publication plots (PNG, 300 DPI)
│   ├── datasets/                # DATASET_CARD.md
│   ├── INITIAL_AUDIT.md         # Initial repository audit report
│   ├── CLAIM_EVIDENCE_MATRIX.md # Claim-to-code traceability matrix
│   ├── EXPERIMENT_REPORT.md     # Detailed numerical experiment findings
│   ├── RESEARCH_GAPS.md         # Documented open research questions
│   ├── CONFERENCE_READINESS.md  # Publication roadmap
│   └── FINAL_AUDIT.md           # Before vs. after transformation audit
├── tests/                       # Comprehensive automated test suite
├── MODEL_CARD.md                # ML model governance & artifact card
├── LIMITATIONS.md               # Technical limitations & synthetic disclosure
├── REPRODUCIBILITY.md           # Step-by-step experiment reproduction guide
└── TASK_PROGRESS.md             # Development milestone tracker
```

---

## 4. Quickstart & Experiment Reproduction

### A. Environment Setup
```bash
# Set up virtual environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r railblock-backend/requirements.txt
pip install scikit-learn pandas ortools matplotlib scipy pytest
```

### B. Execute Research Experiment Suite
```bash
python3 research/experiments/run_all_experiments.py
```
This executes all 8 benchmark modules in sequence and generates all figures in `research/figures/`.

### C. Run Backend API Server
```bash
cd railblock-backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```
Interactive API documentation: `http://localhost:8080/docs`.

### D. Run Automated Test Suite
```bash
pytest tests/ -v
```

---

## 5. Ethical AI & Railway Safety Disclaimer
Software constraint checks and machine learning models are **advisory decision-support tools**. In accordance with Indian Railways General & Subsidiary Rules (G&SR 1976 Rule 15.06), **all physical track possessions require formal sanction from the authorized Section Controller and exchange of Private Numbers with Station Masters**. RAILBLOCK does not grant autonomous track possession.
