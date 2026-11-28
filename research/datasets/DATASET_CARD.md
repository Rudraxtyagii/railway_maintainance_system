# Dataset Card: Synthetic Indian Railways Corridor Maintenance Benchmark

## 1. Dataset Summary
- **Dataset Name:** Synthetic High-Density Corridor Maintenance Execution Dataset
- **Version:** v4.0 (Reproducible Procedural Generator)
- **Generator Implementation:** [`railblock-backend/app/ml/dataset.py`](file:///Users/kakulrathi/SIH-FINAL/railway_maintainance_system/railblock-backend/app/ml/dataset.py)
- **Default Sample Size:** 2,400 maintenance block execution records
- **Evaluation Splits:** Chronological 80/20 train/test split (1,920 train, 480 holdout test)
- **Random Seed:** 42 (deterministic reproducibility)

## 2. Authenticity & Ethical Declaration
> [!IMPORTANT]
> **Synthetic Origin Disclosure:** This dataset is **entirely synthetic** and was created using stochastic parametric models. It does **not** contain proprietary or classified operational data from the Centre for Railway Information Systems (CRIS), the Ministry of Railways, or the Control Office Application (COA). No proprietary railway credentials or network telemetry were used.

## 3. Data Generation Methodology & Domain Assumptions
The procedural generator simulates maintenance requests and executed possession logs across 4 high-density trunk routes of Indian Railways:
- **Corridors Represented:**
  1. `NDLS-GZB`: Northern Railway (Delhi Division), 28.4 km quadruple track, suburban + express traffic density (weight 0.40).
  2. `DDU-PRYJ`: North Central Railway (Prayagraj Division), 152.8 km triple track, heavy freight spine (weight 0.25).
  3. `BCT-ST`: Western Railway (Mumbai Central Division), 263.0 km quadruple track, mixed high-speed (weight 0.20).
  4. `HWH-KGP`: South Eastern Railway (Kharagpur Division), 115.0 km triple track, industrial approaches (weight 0.15).

- **Departmental Frequencies (Calibrated to Annual Maintenance Ratio):**
  - Engineering (Permanent Way): 45% (Track tamping, deep screening, rail renewals)
  - Signal & Telecom (S&T): 25% (Point machines, axle counters, electronic interlocking)
  - Traction Distribution (TRD): 22% (25kV OHE isolation, cantilever overhaul)
  - Operating (Traffic): 8% (Yard shunting margins, level crossings)

## 4. Feature Schema

| Field Name | Type | Value Range / Categories | Description |
| :--- | :--- | :--- | :--- |
| `timestamp` | Datetime | Jan 2025 onwards (chronological) | Sequence timestamp of maintenance execution |
| `department` | Categorical | Engineering, S&T, TRD, Operating | Railway functional department |
| `maintenance_subtype` | Categorical | 14 discrete subtype tasks | Specific engineering maintenance task |
| `track_machine_type` | Categorical | BCM, CSM, UNIMAT, TOWER_WAGON, NONE | On-track heavy machinery mobilization |
| `corridor` | Categorical | NDLS-GZB, DDU-PRYJ, BCT-ST, HWH-KGP | HDN route identifier |
| `line` | Categorical | UP Main, DN Main, UP Slow, DN Slow, 3rd Line | Specific physical track line |
| `severity` | Categorical | Critical, High, Medium, Low | Track defect urgency ranking |
| `asset_condition` | Categorical | IMMINENT_FAILURE, DEGRADED, PREVENTIVE | Track asset degradation state |
| `weather` | Categorical | Clear, Rain, Fog, Storm | Atmospheric operating conditions |
| `is_night_shift` | Binary (0/1) | 0 (Day: 11:00-13:30), 1 (Night: 01:30-04:30) | Shift timing |
| `requires_power_block` | Binary (0/1) | 0 = No, 1 = 25kV OHE isolation | Traction de-energization requirement |
| `requires_traffic_block` | Binary (0/1) | 1 = Track possession required | Traffic halt requirement |
| `signalling_disconnection` | Binary (0/1) | 0 = Normal, 1 = Form S&T 1030 issued | S&T interlocking disconnection |
| `overdue_days` | Integer | $0 \dots 30$ days (exponential distribution) | Maintenance backlog delay |
| `traffic_density` | Float | $3.0 \dots 5.5$ trains/hour | Sectional traffic saturation |
| `requested_duration` | Float | $1.0 \dots 5.0$ hours | Initial requested possession time |
| `actual_duration` | Float | $0.5 \dots 7.5$ hours | True executed duration including overruns |
| `is_overrun` | Binary (0/1) | 0 = On time, 1 = Actual > Requested + 0.05h | Ground-truth overrun label |
| `overrun_minutes` | Float | $\ge 0.0$ minutes | Duration overrun magnitude |
| `recommended_buffer_mins` | Integer | $10 \dots 60$ minutes | Target safety margin buffer |

## 5. Data Splitting & Leakage Prevention
- **Chronological Ordering:** Records are sorted by simulated execution timestamp. The first 80% ($N=1920$) form the training split; the final 20% ($N=480$) form the holdout test set.
- **Zero Future Leakage:** Feature transformers (OneHotEncoder, StandardScaler, SimpleImputer) are fitted exclusively on the training split and applied to the test split.
- **Target Isolation:** Target variables (`actual_duration`, `is_overrun`, `overrun_minutes`) are strictly isolated from the feature matrix $\mathbf{X}$.

## 6. Known Limitations
1. **Simplified Station Topologies:** Station layouts are modeled as 12 nodal points without micro-level turnout geometry.
2. **Deterministic Weather Distribution:** Weather categories are sampled from static prior probabilities without seasonal weather transition matrices.
3. **Absence of Real Telemetry:** Does not model real-time axle counter failures or live OHE current fluctuation telemetry.
