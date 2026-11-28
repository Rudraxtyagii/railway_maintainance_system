# RAILBLOCK: Machine Learning & Constraint Optimization Integration Report

**System Version:** RAILBLOCK Decision-Support Prototype (Academic Benchmark Edition)  
**Classification:** Research & Decision Support Prototype (SIH Problem Statement 26027)  
**Primary Engine:** ML-Assisted 2-Pass Greedy Constraint Satisfaction + Independent Schedule Validator  
**Alternative Solver:** OR-Tools CP-SAT (Mathematical CSP Solver)  
**Audit Status:** Experimentally Validated (Holdout Evaluated)

---

## 1. Architectural Overview & Design Principles

This report documents the architectural integration between the **Machine Learning Predictive Intelligence Pipeline** (`app/ml/pipeline.py`, `app/routers/ml_optimization.py`), the **Scheduling Engines** (`app/routers/optimization.py`, `app/services/cpsat_solver.py`), and the **Independent Schedule Validator** (`app/services/schedule_validator.py`).

### Fundamental Operational Invariants
1. **Machine Learning is Strictly Advisory:** ML predicts physical execution duration, overrun risk, and recommended buffer margins. ML never makes autonomous scheduling or safety decisions.
2. **Deterministic Constraint Dominance:** Hard physical constraints (single track possession, 25kV traction power alignment, shared machinery exclusion, and train headway clearance) are enforced deterministically. Software constraint checks do not substitute for official railway operating certification (G&SR 1976 Rule 15.06).
3. **Independent Schedule Validation:** All generated schedules must be validated by an independent validation module (`ScheduleValidator`) before being presented to the Section Controller.

```
                    MAINTENANCE REQUISITIONS (TaskDB)
                                   │
                                   ▼
                   FEATURE EXTRACTION & SCHEMA VALIDATION
                   [Dept, Subtype, Line, Corridor, Overdue, Power/Traffic]
                                   │
                                   ▼
                   RAILWAY ML PIPELINE (app/ml/pipeline.py)
                   1. GradientBoostingRegressor (Mean Duration)
                   2. Quantile GradientBoostingRegressor (P95 Buffer)
                   3. CalibratedClassifierCV (Overrun Risk %)
                                   │
                   ┌───────────────┴───────────────┐
                   ▼                               ▼
       TRAINED ARTIFACT HIT             MODEL FAILURE / FALLBACK
       Artifact: railway_block_model_v3  Conservative Fallback:
       - Pred Duration: GBDT             - Pred Duration: Requested * 1.15
       - Buffer: P95 Delta               - Buffer: 15 mins conservative
       - Risk %: Calibrated Prob         - Overrun Risk: -1.0 (Unknown)
                   └───────────────┬───────────────┘
                                   │
                                   ▼
                   DERIVED PLANNING PARAMETERS
                   planningDurationHours = predictedDuration + (bufferMinutes / 60)
                   effectivePriority = priorityScore + (overrunRiskPercent * 0.1)
                                   │
                                   ▼
                   SCHEDULING ENGINE EXECUTION
                   Pass 1: Registered Corridor Timetable Windows
                   Pass 2: Dynamic Night Window Synthesis
                   (Capacity Rule: planningDurationHours <= windowCapacity)
                                   │
                                   ▼
                   INDEPENDENT SCHEDULE VALIDATOR
                   (app/services/schedule_validator.py)
                   11 Automated Hard Constraint & Headway Checks
                                   │
                                   ▼
                   SECTION CONTROLLER HITL GATE
                   (Human Review, Sanction, or Rejection)
```

---

## 2. ML Inference Lifecycle & Fallback Mechanisms

### 2.1 Model Artifact Loading Procedure
- The ML pipeline stores trained weights in `app/ml/artifacts/railway_block_model_v3.joblib`.
- At application startup or on first inference request, `get_or_train_pipeline()` attempts to load the persistent artifact via `joblib.load()`.
- If the artifact does not exist on disk, the pipeline automatically trains on the synthetic domain dataset (`app/ml/dataset.py`, $N=2400$, seed=42) and persists the artifact.

### 2.2 When the Trained Model is Used
The trained scikit-learn pipeline is utilized whenever:
1. `predict_maintenance_task(task)` is invoked from the scheduling router (`app/routers/optimization.py`).
2. Batch predictions are requested via `/api/optimization/ml/predict-duration`.
3. CP-SAT cluster solver invokes task parameter estimation (`app/services/cpsat_solver.py`).

### 2.3 Fallback Behavior on Inference Failure
In prior revisions, an unhandled inference exception produced optimistic fallbacks ($0.0\%$ overrun risk, "Low" risk level, and zero buffer), which risked unjustifiable confidence.

**Corrected Fallback Protocol (v4.0):**
If ML inference fails (e.g., missing features, corrupt artifact, unhandled categorical level):
```python
except Exception as exc:
    logger.warning(f"ML prediction fallback for task {tid}: {exc}")
    pred_dur = req_duration
    overrun_pct = -1.0            # Sentinel indicating prediction failure
    risk_lvl = "Unknown"          # Explicitly unverified risk
    rec_buf = 15                  # Conservative 15-minute standard railway buffer
    plan_dur = round(req_duration + (rec_buf / 60.0), 2)
    eff_score = float(base_prio)  # Revert to raw controller priority
    ml_ok = False                 # Flagged as unassisted in audit metadata
```

---

## 3. How Predictions Influence Scheduling Decisions

| Parameter | Extraction Source | Effect on Constraint Solver |
| :--- | :--- | :--- |
| **`predictedDurationHours`** | GBR Mean Estimator | Replaces raw requested duration to prevent schedule under-allocation. |
| **`recommendedBufferMinutes`** | Quantile P95 Model ($\alpha=0.95$) | Reserved window buffer preventing downstream passenger train headway infringement. |
| **`planningDurationHours`** | $\text{predicted} + \frac{\text{buffer}}{60}$ | Hard upper bound: task is excluded from windows where $\text{plan\_dur} > \text{capacity}$. |
| **`effectiveScore`** | $\text{basePriority} + (\text{overrunRisk} \times 0.1)$ | Soft priority ranking: tasks with high historical overrun risk are planned in earlier slots. |
| **`isHardConflict`** | 13 Railway Conflict Rules | Hard exclusionary constraint: clashing tasks cannot share a corridor block. |

---

## 4. Duration Clipping Bug Remediation

### The Identified Defect:
Previously, the solver computed planning duration as $\text{predicted} + \text{buffer}$, but subsequently capped block duration at window capacity:
$$\text{allocated} = \min(\text{capacity}, \text{planningDurationHours})$$
If a task required 3.0h duration + 1.0h buffer (4.0h total) in a 3.0h window, the solver allocated 3.0h, silently discarding the required 1.0h safety buffer.

### The Remediation:
In `app/routers/optimization.py`, explicit pre-allocation capacity gating is enforced:
```python
# Hard Constraint 3b: Planning Duration Limit
plan_dur = task_ml_meta[tid]["planningDurationHours"]
if plan_dur > capacity:
    continue  # Task is NOT packed into insufficient window; deferred to alternative window
```
If no registered or synthetic window can accommodate the required planning duration without truncation, the task is left unscheduled with reason:
`"Corridor window capacity insufficient for required duration plus safety buffer."`

---

## 5. Independent Schedule Validation Results

The independent validation engine (`app/services/schedule_validator.py`) inspects all schedules post-optimization.

### Evaluated Invariants:
1. `VAL-01-DUP-TASK`: Zero duplicate task assignments.
2. `VAL-02-ZERO-DUR`: Positive duration and logical clock ordering ($t_{start} < t_{end}$).
3. `VAL-03-TRUNC-DUR`: Allocated duration $\ge$ required planning duration.
4. `VAL-04-CAP-EXCEED`: Block duration does not exceed registered corridor window capacity.
5. `VAL-05-LINE-COLLISION`: Zero temporal overlaps on identical physical tracks ($UP \ne DN$).
6. `VAL-06-BUNDLE-CLASH`: Zero bundled tasks with hard mutual exclusion conflicts.
7. `VAL-07-MACHINE-CONTENTION`: Shared machinery single-allocation constraint.
8. `VAL-08-TRAIN-ENCROACHMENT`: 15-minute Working Time Table passenger train headway clearance.
