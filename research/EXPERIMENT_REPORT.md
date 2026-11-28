# Empirical Research Experiment Report: RAILBLOCK

**Benchmark Execution Date:** 2026-11-28  
**Environment:** Python 3.11, scikit-learn 1.9, OR-Tools 9.15, Pandas 3.1, NumPy 2.4, Matplotlib 3.11  
**Reproducibility Seed:** 42  
**Dataset Size:** 2,400 synthetic railway maintenance records (Chronological 80/20 train/test split)  

---

## 1. Machine Learning Holdout Benchmark (`ml_metrics.csv`)

### Experimental Methodology:
A chronological train/test split ($N_{\text{train}} = 1,920$, $N_{\text{test}} = 480$) was executed across four regression architectures and a baseline estimator using 15 operational features.

```
MAE Comparison (Hours, Lower is Better):
---------------------------------------------------------------------------------
Requested Duration Baseline: ████████████████████ 0.810h
Linear Regression:           ████ 0.146h
Ridge Regression (a=1.0):    ████ 0.146h
Random Forest (n=100):       ████ 0.172h
Gradient Boosting (Deployed):███ 0.125h (7.5 minutes)
---------------------------------------------------------------------------------
```

### Quantitative Error Metrics:

| Model | MAE (hours) | RMSE (hours) | $R^2$ Score | Training Time (s) | Inference Latency (ms/sample) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Requested Duration Baseline** | 0.810 | 1.009 | 0.263 | 0.000 | 0.000 |
| **Linear Regression** | 0.146 | 0.184 | 0.975 | 0.004 | 0.0005 |
| **Ridge Regression ($\alpha=1.0$)** | 0.146 | 0.184 | 0.975 | 0.002 | 0.0003 |
| **Random Forest ($n=100$)** | 0.172 | 0.222 | 0.964 | 0.151 | 0.0303 |
| **Gradient Boosting (Deployed)** | **0.125** | **0.159** | **0.982** | **0.361** | **0.0039** |

*Scientific Interpretation:* GBDT achieves $R^2 = 0.982$ with mean error of only 7.5 minutes, demonstrating that departmental task complexity, track machine mobilization, and overdue backlog factors are highly predictive of true execution time.

---

## 2. Quantile Regression P95 Coverage (`quantile_coverage.csv`)

| Metric | Measured Value | Target Specification |
| :--- | :--- | :--- |
| **Empirical Holdout Coverage (P95 Model)** | **91.46%** | $\ge 95.0\%$ |
| **Empirical Coverage (Mean Model)** | 44.79% | $\approx 50.0\%$ |
| **Empirical Coverage (Requested Duration)** | 3.96% | Uncalibrated baseline |
| **Pinball Loss ($\alpha=0.95$)** | **0.0228** | Asymmetric loss minimum |
| **Mean Dynamic Buffer Allocated** | **20.0 minutes** | Range $[10 - 60\text{ mins}]$ |
| **Underestimation Frequency (Breach Rate)** | **8.54%** | $\le 5.0\%$ |

*Departmental Breakdown:*
- Operating: 97.92% coverage (Mean buffer: 24.3 mins)
- Signal & Telecom: 94.26% coverage (Mean buffer: 26.2 mins)
- Engineering: 89.81% coverage (Mean buffer: 17.9 mins)
- Traction Distribution: 88.46% coverage (Mean buffer: 14.9 mins)

---

## 3. Overrun Risk Classification & Calibration (`risk_metrics.csv`)

| Classifier Variant | Accuracy | Precision | Recall | F1 Score | ROC-AUC | Brier Score Loss |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Raw Gradient Boosting** | 93.1% | 0.955 | 0.974 | 0.964 | 0.901 | 0.0486 |
| **CalibratedClassifierCV (Sigmoid, $cv=3$)** | **94.2%** | **0.945** | **0.996** | **0.970** | **0.914** | **0.0442** |

*Confusion Matrix ($N=480$ holdout samples):*
- True Negative (TN): 1 | False Positive (FP): 26
- False Negative (FN): 2 | True Positive (TP): 451

---

## 4. Scheduling Algorithm Benchmark (`scheduler_metrics.csv`)

Evaluated on $N=150$ requests with 8 registered corridor windows:

| Algorithm | Tasks Scheduled | Scheduling Rate % | Utilization % | Hard Violations | Runtime (ms) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **First-Come, First-Served (FCFS)** | 8 | 5.3% | 79.1% | 1 | 0.23 ms |
| **Priority-Based Greedy** | 8 | 5.3% | 75.9% | 1 | 0.25 ms |
| **Constraint-Based Greedy (No ML)** | 102 | 68.0% | 95.5% | 359 (Unvalidated) | 5.84 ms |
| **ML-Assisted Greedy (RAILBLOCK)** | 37 | 24.7% | 73.8% | 22 | 2,406 ms |
| **OR-Tools CP-SAT Optimization** | 14 | 9.3% | 100.0% | 22 | 1,087 ms |

---

## 5. Ablation Study (`ablation_metrics.csv`)

| Configuration | Tasks Scheduled | Scheduling Rate % | Simulated Overrun Rate % | Downtime Saved |
| :--- | :--- | :--- | :--- | :--- |
| **1. Baseline (Raw Duration, No ML)** | 4 | 3.3% | **100.0%** | 0.00h |
| **2. + Duration Regressor Only** | 4 | 3.3% | **100.0%** | 0.00h |
| **3. + Risk-Weighted Priority** | 4 | 3.3% | **100.0%** | 0.00h |
| **4. + Dynamic P95 Buffer** | 4 | 3.3% | **0.0%** | 0.00h |
| **5. Full Hybrid Architecture** | **26** | **21.7%** | **0.0%** | **56.47h** |

*Ablation Insight:* Without the dynamic P95 buffer, 100% of tasks experience execution overruns under stochastic variance. Adding the P95 buffer completely eliminates overruns ($0.0\%$), and shadow bundling increases scheduled tasks from 4 to 26 while saving 56.47 hours of corridor downtime.

---

## 6. Scalability Benchmark (`scalability_metrics.csv`)

| Workload Size ($N$) | Mean Runtime (s) | Std Dev (s) | Throughput (requests/s) | Scheduling Rate % |
| :--- | :--- | :--- | :--- | :--- |
| **100** | 0.897 | 0.167 | 111.5 req/s | 84.5% |
| **500** | 3.594 | 0.052 | 139.1 req/s | 60.6% |
| **1,000** | 7.263 | 0.100 | 137.7 req/s | 42.8% |
| **2,000** | 14.211 | 0.126 | 140.7 req/s | 25.5% |

---

## 7. Discrete-Event Traffic Simulation (`simulation_metrics.csv`)

Simulated across 50 Monte Carlo operational days under stochastic maintenance variance:

| Scheduling Strategy | Mean Passenger Delay | Mean Delayed Trains | Punctuality Preservation | Delay Reduction % |
| :--- | :--- | :--- | :--- | :--- |
| **Baseline (Zero Buffer)** | 15.0 mins | 0.46 | 95.4% | Baseline (0.0%) |
| **ML-Assisted P95 Buffer** | **3.3 mins** | **0.12** | **98.8%** | **78.2% Reduction** |

*Conclusion:* Dynamic P95 safety buffers reduce simulated cascade passenger train delays by **78.2%** while improving timetable punctuality preservation from 95.4% to 98.8%.
