# Reproducibility Guide: RAILBLOCK Experimental Benchmark Suite

This guide details the exact steps to reproduce every experimental metric, table, and figure presented in the RAILBLOCK research paper and documentation.

---

## 1. Environment Requirements
- **OS:** macOS (Apple Silicon / Intel) or Linux (Ubuntu 22.04+)
- **Python Version:** Python 3.11+
- **Core Dependencies:**
  - `numpy>=1.26.0`
  - `pandas>=2.2.0`
  - `scikit-learn>=1.4.0`
  - `scipy>=1.12.0`
  - `ortools>=9.9.0`
  - `matplotlib>=3.8.0`
  - `fastapi>=0.110.0`
  - `sqlalchemy>=2.0.0`
  - `pytest>=8.0.0`

---

## 2. Setup & Virtual Environment

```bash
# Clone repository
git clone https://github.com/Rudraxtyagii/railway_maintainance_system.git
cd railway_maintainance_system

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r railblock-backend/requirements.txt
pip install scikit-learn pandas ortools matplotlib scipy pytest
```

---

## 3. Reproducing Research Experiments

All experimental scripts reside in [`research/experiments/`](file:///Users/kakulrathi/SIH-FINAL/railway_maintainance_system/research/experiments/).

### A. Run Complete Suite (One Command)
```bash
python3 research/experiments/run_all_experiments.py
```
*Total execution time:* Approximately 1.5 - 2.0 minutes.

### B. Run Individual Experiment Modules

#### 1. Machine Learning Duration Prediction Benchmark
```bash
python3 research/experiments/train_models.py --samples 2400 --seed 42
```
*Output File:* `research/results/ml_metrics.csv`

#### 2. Quantile Regression Empirical P95 Buffer Coverage
```bash
python3 research/experiments/evaluate_quantile_coverage.py --samples 2400 --seed 42
```
*Output Files:* `research/results/quantile_coverage.csv`, `research/results/quantile_by_department.csv`

#### 3. Overrun Risk Classification & Brier Score Calibration
```bash
python3 research/experiments/evaluate_risk_calibration.py --samples 2400 --seed 42
```
*Output File:* `research/results/risk_metrics.csv`

#### 4. Scheduling Algorithm Comparative Benchmark (5 Algorithms)
```bash
python3 research/experiments/benchmark_schedulers.py --requests 150 --seed 42
```
*Output File:* `research/results/scheduler_metrics.csv`

#### 5. Ablation Study
```bash
python3 research/experiments/ablation_study.py --requests 120 --seed 42
```
*Output File:* `research/results/ablation_metrics.csv`

#### 6. Scalability Stress Test
```bash
python3 research/experiments/scalability_test.py --sizes 100 500 1000 2000
```
*Output File:* `research/results/scalability_metrics.csv`

#### 7. Discrete-Event Traffic Simulation
```bash
python3 research/experiments/railway_simulation.py --runs 50 --seed 42
```
*Output File:* `research/results/simulation_metrics.csv`

#### 8. Generate Research Publication Figures
```bash
python3 research/experiments/generate_figures.py
```
*Output Directory:* `research/figures/*.png`

---

## 4. Running the Test Suite
```bash
# Run backend validation test suite
pytest tests/ -v
```
