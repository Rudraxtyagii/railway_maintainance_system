# Technical Limitations & Research Gaps

**Project:** RAILBLOCK (SIH Problem Statement 26027)  
**Document Classification:** Academic Integrity & Technical Limitations Declaration  

---

## 1. Data Limitations

### 1.1 Synthetic Dataset Origin
The primary limitation of this research is the reliance on procedurally generated synthetic data (`app/ml/dataset.py`). Although the generator is parameterized with operational distributions published in RDSO manuals and corridor timetables, synthetic distributions cannot fully capture:
- Extreme weather anomalies (monsoon ballast washouts, extreme cold rail fractures).
- Unexpected human supervisor behavioral delays during emergency block execution.
- Real-world telemetry sensor drift in track circuits and axle counters.

### 1.2 Unverified Real-Data Generalizability
Evaluated holdout coverage (91.46%) and $R^2$ scores (0.982) reflect model performance on synthetic holdouts. Performance on actual Indian Railways COA / FOIS production logs has not been verified.

---

## 2. Algorithmic Limitations

### 2.1 Greedy Feasibility vs. Mathematical Optimality
The 2-pass greedy scheduler (`app/routers/optimization.py`) prioritizes sub-second real-time responsiveness. It guarantees constraint feasibility, but does **NOT** guarantee global mathematical optimality. The exact OR-Tools CP-SAT formulation guarantees mathematical optimality within small corridor clusters, but scales exponentially on unrestricted global network formulations.

### 2.2 Microscopic vs. Mesoscopic Track Topology
The current spatial conflict engine operates at a **mesoscopic section level** (inter-station track lines such as `UP Main`, `DN Main`, `UP Slow`, `DN Slow`). It does not model microscopic switch and crossing geometry (e.g., individual turnout points and tongue rails) within station yards.

---

## 3. Modeling Clarifications

### 3.1 Spatio-Temporal Graph Neural Network (ST-GNN)
The ST-GNN implementation in the repository is a **custom NumPy prototype** (`app/ml/st_gnn/model.py`) operating on 12 corridor nodes. It is not built on PyTorch Geometric, and its training logs reflect synthetic benchmark training. It is not currently integrated into the primary scheduling critical path.

### 3.2 LLaMA-3-8B & LoRA Fine-Tuning
The LLaMA-3 module is a **deterministic rule-based template engine** matching statutory clauses from G&SR 1976 and ACTM. It does not run an active 8-billion parameter generative model in lightweight local inference mode.

---

## 4. Operational Safety Invariants

Software constraint checks (`ScheduleValidator`) are mathematical and regulatory decision-support aids. They do **NOT** constitute statutory railway safety certification. Physical track possession must always comply with General & Subsidiary Rules (G&SR 1976 Rule 15.06) via explicit Section Controller authorization and Station Master Private Number exchange.
