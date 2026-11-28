# RAILBLOCK: Initial Source Code Audit Report

**Audit Date:** 2026-11-28
**Auditor:** Automated repository analysis
**Scope:** Complete backend, ML pipeline, scheduling algorithms, documentation

---

## 1. Project Classification

RAILBLOCK is a **research and decision-support prototype** developed for Smart India Hackathon Problem Statement 26027.
It investigates automated railway maintenance block planning using machine learning and constraint-based optimization.

> [!IMPORTANT]
> This is NOT an official Ministry of Railways product, NOT a CRIS production system, and NOT certified for real railway operations.

---

## 2. Feature Classification Matrix

| Feature | Status | Evidence |
|---------|--------|----------|
| Two-pass greedy scheduling | **Implemented** | `app/routers/optimization.py` L116-654 |
| CP-SAT optimization | **Implemented** | `app/services/cpsat_solver.py` L60-291 |
| Gradient Boosting duration prediction | **Implemented** | `app/ml/pipeline.py` L120-128 |
| Quantile regression (P95) | **Implemented** | `app/ml/pipeline.py` L132-140 |
| Calibrated overrun risk classifier | **Implemented** | `app/ml/pipeline.py` L144-152 |
| Conflict detection (13 classes) | **Implemented** | `app/services/conflict_detector.py` L51-244 |
| Synthetic dataset generation | **Implemented** | `app/ml/dataset.py` L28-147 |
| Scalable partitioned scheduler | **Implemented** | `app/services/scalable_scheduler.py` L26-205 |
| Incremental re-optimization | **Implemented** | `app/services/scalable_scheduler.py` L142-186 |
| Priority engine | **Implemented** | `app/services/priority_engine.py` |
| HITL approval status fields | **Partially implemented** | Status fields exist; complete workflow needs testing |
| ST-GNN model | **Custom NumPy implementation** | NOT PyTorch Geometric; custom GCN+GRU in NumPy (`app/ml/st_gnn/model.py`) |
| Fine-tuned LLaMA 3 8B | **NOT implemented** | Deterministic rule-based string templates (`app/ml/llama3_rulebook/rulebook_engine.py`) |
| LoRA fine-tuning | **NOT implemented** | No actual model weights, training artifacts, or HuggingFace pipeline |
| Independent schedule validation | **NOT implemented** | No post-scheduling constraint validator |
| Resource-aware scheduling | **NOT implemented** | No crew/equipment resource model |
| Railway traffic simulation | **NOT implemented** | No simulation engine |
| Automated test suite | **Partially implemented** | Test files exist but have not been independently reproduced |

---

## 3. Critical Code Problems Confirmed

### 3.1 Hard-coded 35% efficiency improvement
- **File:** `app/routers/optimization.py` L332
- **Code:** `"efficiencyGainPercent": efficiency_gain if efficiency_gain > 0 else 35.0`
- **Impact:** When only one task is packed per block (`efficiency_gain == 0`), the system reports 35% efficiency gain
- **Fix required:** Return 0.0 or null when no bundling gain exists

### 3.2 Duration clipping at window capacity
- **File:** `app/routers/optimization.py` L235-238, L404-406
- **Code:** `used_hours = min(capacity, max(task_ml_meta[t["id"]]["planningDurationHours"] for t in packed))`
- **Impact:** ML-recommended buffers are silently truncated when planning duration exceeds window capacity
- **Fix required:** Mark as unscheduled when required duration exceeds capacity

### 3.3 ML failure produces zero-risk fallback
- **File:** `app/routers/optimization.py` L166-174
- **Code:** On exception: `overrun_pct = 0.0`, `risk_lvl = "Low"`, `rec_buf = 0`
- **Impact:** Failed ML inference falsely classifies task as low-risk with no buffer
- **Fix required:** Return unknown-risk status with conservative fallback

### 3.4 Incorrect solver engine metadata
- **File:** `app/routers/optimization.py` L619
- **Code:** `solver_engine="Hybrid ML + OR-Tools CP-SAT (v9.15)"`
- **Impact:** Greedy scheduler records its execution as CP-SAT
- **Fix required:** Use accurate engine name matching actual algorithm

### 3.5 Hard-coded safety_validated=True
- **File:** `app/routers/optimization.py` L304, L369, L472, L537
- **Code:** `"safetyValidated": True` / `safety_validated=True`
- **Impact:** Safety validation is asserted without independent verification
- **Fix required:** Derive from actual constraint validation results

### 3.6 Inflated available-window count
- **File:** `app/routers/optimization.py` L108
- **Code:** `"availableWindows": max(len(windows_list), len(corridors_covered) * 2 ...)`
- **Impact:** Displayed window count may exceed actual registered windows
- **Fix required:** Report registered and estimated windows separately

### 3.7 Hard-coded ML insights
- **File:** `app/routers/ml_optimization.py` L288-311
- **Code:** Returns hard-coded `"averageDurationAccuracy": "94.6%"`, `predictedDowntimeReductionPercent=41.8`
- **Impact:** Dashboard displays fabricated metrics not derived from actual model evaluation
- **Fix required:** Compute from actual model evaluation or return unavailable

---

## 4. ST-GNN Assessment

The ST-GNN implementation at `app/ml/st_gnn/model.py` is a **custom NumPy implementation** of GCN + GRU architecture.
It is NOT built on PyTorch Geometric as documentation claims.

**Key findings:**
- Forward pass with spatial graph convolution and temporal GRU: **implemented in NumPy**
- Training step with BCE + Huber loss: **implemented** (`train_step` method)
- Weight saving/loading: **implemented** (`save_weights`/`load_weights`)
- Training metrics file at `weights/training_metrics.json`: **contains plausible training curves**
- Training script at `train_st_gnn_pytorch.py`: needs verification
- The model operates on 12 station nodes with 6 input features

**Verdict:** The ST-GNN exists as a working custom neural network, but:
1. It is NOT PyTorch Geometric - it's plain NumPy
2. Training metrics need independent reproduction
3. The model predicts conflict risk, not maintenance duration (separate from the main scheduling pipeline)
4. It is NOT integrated into the main greedy scheduling flow (only used via dual_model_service.py endpoint)

---

## 5. LLaMA 3 / LoRA Assessment

The file `app/ml/llama3_rulebook/rulebook_engine.py` implements a **deterministic rule-based template engine**.

**Key findings:**
- No actual LLM inference occurs (no transformers, torch, or API calls)
- `explain_block_decision()` uses if/else logic to select statutory clauses
- The class name `LLaMA3RulebookEngine` is misleading
- `adapter_loaded` checks only if `fine_tune_metrics.json` exists (not actual model weights)
- `fine_tune_metrics.json` contains fabricated training metrics (`training_time_seconds: 0.0`)
- No LoRA adapter weights exist

**Verdict:** This is NOT a fine-tuned LLaMA model. It is a template-based explanation generator.
The documentation claiming "Fine-Tuned LLaMA-3-8B" must be corrected.

---

## 6. Dataset Assessment

The file `app/ml/dataset.py` generates a **fully synthetic** dataset using NumPy random number generators.

**Key findings:**
- `generate_railway_historical_dataset(sample_size=2400, seed=42)` creates synthetic records
- Data distributions are hand-crafted (department weights, corridor probabilities)
- The comment "calibrated against RDSO & CRIS COA maintenance logs" is unverified
- No actual historical data files exist in the repository
- The dataset is regenerated each time the pipeline trains (deterministic via seed)

**Verdict:** All datasets are synthetic. The identifiers IR-HIST-V3, IR-ST-GRAPH-V2, IR-RULEBOOK-LORA-V1 are labels for synthetic generators, not real data sources.

---

## 7. Scheduling Algorithm Assessment

### Greedy Scheduler (optimization.py)
- Two-pass approach: window matching, then synthetic night window generation
- ML predictions used for duration and buffer planning
- Conflict checking against existing ConflictDB records
- Bundles compatible tasks on same corridor/date

### CP-SAT Solver (cpsat_solver.py)
- Genuine OR-Tools CP-SAT implementation
- NoOverlap constraints on same line and shared machinery
- Train path protection with 15-min headway buffer
- Multi-objective: priority-weighted with overrun and delay penalties
- Properly reports OPTIMAL/FEASIBLE/INFEASIBLE states

### Integration Issue
The main `/api/optimization/run` endpoint uses the greedy scheduler but records metadata claiming CP-SAT.
The CP-SAT solver is available through the scalable_scheduler but not directly exposed as the primary endpoint.

---

## 8. Documentation Problems

| Document | Problem |
|----------|---------|
| AI_MODELS_DOCUMENTATION.md | Claims official Ministry of Railways affiliation; claims production deployment; unverified accuracy figures |
| ML_CSP_INTEGRATION_REPORT.md | Does not distinguish heuristic fallback from trained model predictions |
| SCHEDULING_ALGORITHM.md | Does not clearly separate greedy vs CP-SAT roles |
| DEPLOYMENT_REPORT.md | Describes system as production-ready |
| TECH_STACK.md | Lists PyTorch Geometric and LLaMA as implemented technologies |

---

## 9. Recommended Priority Fixes

**P0 (Critical Correctness):**
1. Remove hard-coded 35% efficiency
2. Fix duration clipping
3. Fix ML failure fallback
4. Correct solver metadata
5. Remove hard-coded safety_validated
6. Fix window count inflation
7. Remove hard-coded ML insights metrics
8. Build independent schedule validator

**P1 (Research Validation):**
1. Run ML model comparison experiments
2. Validate quantile coverage
3. Benchmark scheduling algorithms
4. Create dataset documentation
5. Automated testing

**P2 (Documentation):**
1. Correct institutional claims
2. Remove unverified performance figures
3. Accurately describe ST-GNN and LLaMA implementations
4. Document synthetic data origin
