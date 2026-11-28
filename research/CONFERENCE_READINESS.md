# Conference Publication Readiness Assessment

**Target Venue:** IEEE International Conference on Intelligent Transportation Systems (ITSC) / IEEE Transactions on Intelligent Transportation Systems (T-ITS)  
**Paper Working Title:**  
*RAILBLOCK: A Risk-Aware Hybrid Machine Learning and Constraint Optimization Framework for Dynamic Railway Maintenance Block Scheduling*

---

## 1. Readiness Audit Checklist

| Requirement | Target Standard | Current Status | Supporting Artifact |
| :--- | :--- | :--- | :--- |
| **Clear Problem Formulation** | Mathematical formulation of corridor block scheduling with hard safety constraints | **COMPLETED** | [`SCHEDULING_ALGORITHM.md`](file:///Users/kakulrathi/SIH-FINAL/railway_maintainance_system/SCHEDULING_ALGORITHM.md) |
| **Baseline Comparisons** | Comparative evaluation against naive baselines and standard algorithms | **COMPLETED** | `ml_metrics.csv` (Requested duration, Linear, Ridge, RF, GBDT) |
| **Quantile & Risk Validation** | Empirical coverage metrics and calibration Brier scores | **COMPLETED** | `quantile_coverage.csv` (91.46% coverage), `risk_metrics.csv` |
| **Ablation Study** | Component-wise ablation isolating value of ML and safety buffers | **COMPLETED** | `ablation_metrics.csv` (0.0% overrun with P95 buffer vs 100% baseline) |
| **Scalability Evaluation** | Stress testing up to thousands of requests with runtime scaling | **COMPLETED** | `scalability_metrics.csv` (100 to 2000 requests, 140 req/s) |
| **Traffic Simulation** | Discrete-event simulation demonstrating delay impact on train operations | **COMPLETED** | `simulation_metrics.csv` (78.2% delay reduction) |
| **Independent Validation** | Independent post-scheduling constraint verification | **COMPLETED** | `ScheduleValidator` in `app/services/schedule_validator.py` |
| **Publication Figures** | High-DPI, un-embellished scientific plots (No purple gradients) | **COMPLETED** | 5 PNG figures in `research/figures/` (300 DPI) |
| **Reproducibility Package** | Complete automated script and lockfiles | **COMPLETED** | `REPRODUCIBILITY.md` & `run_all_experiments.py` |
| **Honest Limitations** | Synthetic data disclosure and unverified claims retraction | **COMPLETED** | `LIMITATIONS.md` & `DATASET_CARD.md` |

---

## 2. Recommended Paper Narrative & Structure

### Section I: Introduction
- Motivation: High-Density Network (HDN) corridor congestion in developing railway networks (e.g., Indian Railways operating at $>140\%$ capacity).
- Conflict between running passenger traffic (Vande Bharat, express trains) and essential track asset renewal.
- Research Gap: Prior scheduling either relies on static timetable rules or purely heuristic packing that ignores stochastic maintenance execution overruns.

### Section II: Related Work
- Railway Maintenance Block Scheduling (RMBS) formulations.
- Machine Learning for Railway Delay and Duration Estimation.
- Constraint Satisfaction Programming (CSP) and Mixed-Integer Linear Programming (MILP) in rail operations.

### Section III: Problem Formulation & Architecture
- Mesoscopic corridor representation: track lines, station sections, and train headway safety buffers.
- Multi-objective mathematical CSP formulation.
- Hybrid architecture: GBDT predictive engine + 2-pass constraint scheduler + independent schedule validation engine.

### Section IV: Predictive Intelligence Pipeline
- Feature space (15 railway operational features).
- Mean duration regressor (GBDT) and empirical P95 quantile buffer regressor ($\alpha=0.95$).
- Calibrated overrun risk classifier (Sigmoid Platt Scaling).

### Section V: Experimental Results & Analysis
- **Model Evaluation:** GBDT achieves $R^2 = 0.982$ with MAE of 7.5 minutes, outperforming the baseline ($R^2 = 0.263$).
- **Quantile Coverage:** Dynamic P95 buffer achieves 91.46% empirical coverage on holdout tasks.
- **Algorithm Comparison:** FCFS vs Priority Greedy vs ML-Assisted Greedy vs CP-SAT.
- **Ablation Study:** P95 buffer eliminates simulated overrun breaches; shadow bundling saves 56.47 hours of downtime.
- **Scalability:** Topological corridor partitioning achieves linear scaling up to 2,000 requests (140 req/s).
- **Traffic Simulation:** Discrete-event simulation demonstrates a 78.2% reduction in downstream train delays.

### Section VI: Limitations & Future Directions
- Disclosure of synthetic procedural data generator.
- Future integration of live CRIS COA telemetry and micro-level yard interlocking.

### Section VII: Conclusion
- Summary of findings: Risk-aware hybrid ML + constraint optimization delivers feasible, buffer-protected maintenance schedules with zero manual guesswork.
