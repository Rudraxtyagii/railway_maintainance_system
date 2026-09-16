# RAILBLOCK — Priority Governance Overhaul Implementation Report
**Document**: Authoritative Specification & Verification of Priority Governance  
**Alignment**: Indian Railways Track Maintenance Operations | Smart India Hackathon PS 26027  
**Engine Version**: 3.0 (Deterministic CSP Urgency Order)  
**Verification Date**: September 2026  

---

## Executive Summary

The **Railblock Priority Governance Overhaul** completely eliminates requester-controlled, manual, and departmental priority manipulation across the entire railway maintenance planning lifecycle. 

Under Indian Railways General & Subsidiary Rules (G&SR), Indian Railways Permanent Way Manual (IRPWM), and Section Controller operating procedures, requesting departments (Engineering/TMS, Traction Distribution/TDMS, Signal & Telecom/SMMS) must never rate their own demands. Permitting departments to select priority creates artificial inflation ("Priority Clashing"), distorts multi-department track slot allocation, and compromises high-density network (HDN) corridor safety.

With this overhaul:
1. **Zero Requester Control**: Priority Scores and Priority Bands can **never** be manually selected, entered, edited, or overridden by any requester or department.
2. **Single Source of Truth**: The priority calculation is strictly deterministic, centralized in [`app/services/priority_engine.py`](file:///c:/SIHHHH/railway_maintainance_system-main/railblock-backend/app/services/priority_engine.py), derived exclusively from objective operational facts. All competing, hardcoded, and legacy formulas across the backend and frontend have been eradicated.
3. **Admin-Only Visibility**: The calculated Priority Score, Priority Band, itemized breakdown, and rationale are strictly confidential to authorized `PLANNER_ADMIN` users (Senior DOM / Central Planning Cell). Non-admin roles (`DEPT_ENGINEER`, `SNT_OFFICER`, `TRD_ENGINEER`, `FIELD_CONTROLLER`) receive sanitized API responses with zero priority metrics.
4. **Governance Invariant Preserved**: Priority strictly dictates ordering/urgency in CSP candidate selection. It **never** auto-approves requests, resolves corridor conflicts, bypasses HITL safety reviews, or issues automated Permits-to-Work (PTW).

---

## 1. Core Audit Questions & Answers

### Q1: Who can influence priority?
**Answer: Only operational facts can influence priority.**  
Neither requesting engineers, nor section controllers, nor administrators can inject arbitrary priority scores. A block request's priority is deterministically computed from:
1. **Maintenance Subtype Base Criticality** (10 to 40 pts) — Derived from Indian Railways regulatory manuals (IRPWM, ACTM, SEM, USFD).
2. **Defect Safety Severity** (5 to 30 pts) — Critical (+30), High (+20), Medium (+10), Low (+5).
3. **Traffic & Passenger Impact** (0 to 20 pts) — Line Closed (+20), Regulated/Speed Restriction (+10), Normal/Zero Delay (+0).
4. **Asset Condition / Track Geometry** (2 to 15 pts) — Imminent Failure / Critical (+15), Degraded / Deteriorated (+8), Preventive (+2).
5. **Overdue Backlog Days** (0 to 20 pts) — Accumulates at +2 pts/day overdue, strictly capped at 20 pts.
6. **HDN Corridor Traffic Density** (0 to 5 pts) — Golden Quadrilateral / HDN corridors (+5 for NDLS-GZB, DDU-PRYJ, MGS-DDU, HWH-BWN, CSMT-KYN; +4 for BCT-VR, BCT-ST, HWH-KGP).
7. **Emergency Flag** (Min 95 floor) — Verified critical safety hazards establish a deterministic floor of 95 pts.

No human user has an input field, select box, or API parameter to set score or band.

### Q2: What is the new formula and where is it defined?
**Answer:** The authoritative formula is defined in [`railblock-backend/app/services/priority_engine.py`](file:///c:/SIHHHH/railway_maintainance_system-main/railblock-backend/app/services/priority_engine.py) in the function `calculate_system_priority()`:

$$\text{Priority Score} = \min(100, \max(10, \text{Subtype Base} + \text{Defect Severity} + \text{Traffic Impact} + \text{Asset Condition} + \text{Overdue Backlog} + \text{Corridor Density}))$$

If `is_emergency = True`, $\text{Priority Score} = \max(95, \text{Calculated Score})$.

**Priority Band Allocation**:
- $\text{Score} \ge 85 \implies \mathbf{P1\_CRITICAL}$
- $70 \le \text{Score} < 85 \implies \mathbf{P2\_HIGH}$
- $45 \le \text{Score} < 70 \implies \mathbf{P3\_MEDIUM}$
- $\text{Score} < 45 \implies \mathbf{P4\_LOW}$

### Q3: How are non-admin users prevented from seeing priority scores and bands?
**Answer: Security is enforced at both the Backend API layer (Database Model serialization) and the Frontend Component layer.**
1. **Backend Database Serialization**: In [`app/db_models.py`](file:///c:/SIHHHH/railway_maintainance_system-main/railblock-backend/app/db_models.py), `TaskDB.to_dict(user_role: Optional[str] = None)` strictly restricts `priorityScore`, `priorityBand`, `priorityBreakdown`, `priorityRationale`, `priorityCalculatedAt`, and `priorityEngineVersion` to `user_role == "PLANNER_ADMIN"`. For any other role, these keys are completely omitted from the JSON payload.
2. **Router Gatekeeping**: In [`app/routers/tasks.py`](file:///c:/SIHHHH/railway_maintainance_system-main/railblock-backend/app/routers/tasks.py), `get_task`, `list_tasks`, `create_task`, and `update_task` pass `current_user.get("role")` to `to_dict()`.
3. **Priority Router Hardening**: In [`app/routers/priority.py`](file:///c:/SIHHHH/railway_maintainance_system-main/railblock-backend/app/routers/priority.py), both `/api/priority/calculate` and `/api/priority/ranking` are guarded with `require_roles(["PLANNER_ADMIN"])`. Requests from department engineers or field controllers return `HTTP 403 Forbidden`.
4. **Frontend Sanitization**: In [`BlockRequests.jsx`](file:///c:/SIHHHH/railway_maintainance_system-main/SIH-Frontend/src/pages/BlockRequests.jsx), the table column and detail modal hide priority elements when `!isPlannerAdmin`, displaying only factual Defect Severity and normal Sanction Status. In [`App.jsx`](file:///c:/SIHHHH/railway_maintainance_system-main/SIH-Frontend/src/App.jsx), `/priority` is restricted via `RoleProtectedRoute`.

### Q4: How is the priority score decoupled from approval and conflict resolution?
**Answer: Priority is strictly an ordering mechanism for the Constraint Satisfaction Problem (CSP) solver.**
- **No Automatic Approval**: A task created with a score of 98/100 (`P1_CRITICAL`) is instantiated with status `PENDING_REVIEW` and `hitl_status = "PENDING_REVIEW"`. It cannot transition to `APPROVED` or `SCHEDULED` without human controller intervention.
- **No Conflict Bypass**: High-priority tasks that temporally or spatially clash with another task on the same corridor are detected by `evaluate_two_tasks_conflict()` and flagged as active conflicts.
- **Strict Approval Guard**: The backend router (`app/routers/hitl.py`) raises `HTTP 409 Conflict` if any user attempts to approve a task while an unresolved conflict exists, regardless of whether its score is 10 or 100.

---

## 2. Before vs. After Implementation Comparison

| Dimension | Previous Implementation (Legacy) | New Implementation (Overhaul) |
| :--- | :--- | :--- |
| **Requester Priority Input** | Dropdown with P1 (Critical), P2 (High), P3 (Medium), P4 (Low) in block request modals. | **Completely Removed**. Request form accepts purely factual operational characteristics. |
| **Client Overrides** | Requester could send `priority_score` or `priorityScore` in JSON payload. | **Strictly Rejected & Ignored**. Priority is re-calculated server-side upon create/update. |
| **Calculation Engine** | Fragmented formulas: `(Weight × 20) + (Overdue × 1.5)` in banners; hardcoded 85/65 in AI Copilot; `task.priority_score = 100` in HITL. | **Single Authoritative Engine** (`app/services/priority_engine.py` v3.0) with deterministic multi-factor evaluation. |
| **Non-Admin API Responses** | Leaked `priorityScore`, `priority_score`, `priority_band` to all requesters. | **Sanitized at DB model layer**. Returns zero priority keys to non-admin roles. |
| **Priority Endpoints** | Publicly accessible to all authenticated roles. | Restricted to `PLANNER_ADMIN` only via `require_roles(["PLANNER_ADMIN"])` (`HTTP 403`). |
| **Frontend UI (Requesters)** | Showed "Formula Score: 78 (10d overdue × wt 3)", priority cards, and weight badges. | Displays factual **Defect Severity** (Critical, High, Medium, Low) and official **Sanction Status** only. |
| **Frontend UI (Planners)** | Displayed rudimentary scores without explanation or component breakdown. | Confidential **System-Calculated Priority Card** with score/100, Band, breakdown components, and rationale. |
| **HITL Emergency Escalation** | Set `task.priority_score = 100` arbitrarily. | Invokes authoritative engine with `is_emergency=True` (establishing audit trail and 95+ safety floor). |

---

## 3. Comprehensive File Breakdown

### Backend Changes
1. [`app/services/priority_engine.py`](file:///c:/SIHHHH/railway_maintainance_system-main/railblock-backend/app/services/priority_engine.py):
   - Centralized, deterministic scoring engine (`v3.0`).
   - Evaluates: Maintenance Subtype Criticality (10–40), Defect Severity (5–30), Traffic Impact (0–20), Asset Condition (2–15), Overdue Backlog (0–20), HDN Corridor Density (0–5), and Emergency Floor (95).
   - Generates itemized `breakdown`, regulatory `reasons`, and audit `rationale`.
2. [`app/db_models.py`](file:///c:/SIHHHH/railway_maintainance_system-main/railblock-backend/app/db_models.py):
   - Added persistence columns to `TaskDB`: `priority_band`, `priority_rationale`, `priority_breakdown`, `priority_calculated_at`, `priority_engine_version`.
   - Updated `to_dict(user_role: Optional[str] = None)` to strip all priority attributes for non-admin callers.
3. [`app/models.py`](file:///c:/SIHHHH/railway_maintainance_system-main/railblock-backend/app/models.py):
   - Configured `TaskCreate` with `model_config = {"extra": "ignore"}` to drop client-supplied priority scores.
   - Made priority fields optional in `Task` schema to allow schema validation of sanitized non-admin outputs.
4. [`app/routers/tasks.py`](file:///c:/SIHHHH/railway_maintainance_system-main/railblock-backend/app/routers/tasks.py):
   - Server-side priority calculation on task creation.
   - Server-side recalculation on operational changes in update task, ignoring client-sent priority scores.
   - Passed `current_user.get("role")` to `to_dict()` across all task endpoints.
5. [`app/routers/priority.py`](file:///c:/SIHHHH/railway_maintainance_system-main/railblock-backend/app/routers/priority.py):
   - Restricted `/api/priority/calculate` and `/api/priority/ranking` to `require_roles(["PLANNER_ADMIN"])`.
6. [`app/domain/railway_registry.py`](file:///c:/SIHHHH/railway_maintainance_system-main/railblock-backend/app/domain/railway_registry.py):
   - Added subtype aliases (`TAMPING_PLAIN_TRACK`, `OHE_ANNUAL_OVERHAUL`, `OHE_FOOT_PATROLLING`).
7. **Eliminated Competing Legacy Formulas**:
   - `app/routers/ingest.py`: Switched to `calculate_system_priority`.
   - `app/routers/ai_copilot.py`: Replaced hardcoded scores with `calculate_system_priority`.
   - `app/routers/hitl.py`: Removed hardcoded score 100 assignment.
   - `app/data.py`: Deprecated legacy priority calculation formula.
8. [`alembic/versions/0003_add_priority_governance_fields.py`](file:///c:/SIHHHH/railway_maintainance_system-main/railblock-backend/alembic/versions/0003_add_priority_governance_fields.py):
   - Database migration adding priority governance columns to PostgreSQL `tasks` table.

### Frontend Changes
1. [`SIH-Frontend/src/pages/BlockRequests.jsx`](file:///c:/SIHHHH/railway_maintainance_system-main/SIH-Frontend/src/pages/BlockRequests.jsx):
   - Removed Priority Score card and selector from requisition submission form.
   - Added operational fact selectors (Maintenance Subtype taxonomy, Traffic Impact, Asset Condition).
   - Replaced table priority column: Requesting departments see factual Defect Severity; Planner Admins see System Priority.
   - Replaced View Detail modal: Planner Admins see confidential itemized breakdown card; Requesting departments see only operational facts and Sanction Status.
   - Deleted unreachable legacy modal with manual P1–P4 selector options.
2. [`SIH-Frontend/src/pages/PriorityScoring.jsx`](file:///c:/SIHHHH/railway_maintainance_system-main/SIH-Frontend/src/pages/PriorityScoring.jsx):
   - Removed obsolete formula banners (`Score = (Weight × 20) + (Overdue × 1.5)`).
   - Updated podium cards and ranking table to show Authoritative Engine v3.0 scores, bands, and factors.
3. [`SIH-Frontend/src/components/common/PriorityBadge.jsx`](file:///c:/SIHHHH/railway_maintainance_system-main/SIH-Frontend/src/components/common/PriorityBadge.jsx):
   - Standardized to display Defect Severity clearly without equating severity to priority bands.
4. [`SIH-Frontend/src/context/AuthContext.jsx`](file:///c:/SIHHHH/railway_maintainance_system-main/SIH-Frontend/src/context/AuthContext.jsx):
   - Disabled `OVERRIDE_PRIORITY` across all roles; granted `VIEW_PRIORITY_METRICS` exclusively to `PLANNER_ADMIN`.
5. [`SIH-Frontend/src/services/priorityService.js`](file:///c:/SIHHHH/railway_maintainance_system-main/SIH-Frontend/src/services/priorityService.js):
   - Removed client-side calculation methods and legacy formula string exports.

---

## 4. 15-Point Automated Test Suite Results

The comprehensive test suite [`railblock-backend/test_priority_governance.py`](file:///c:/SIHHHH/railway_maintainance_system-main/railblock-backend/test_priority_governance.py) was executed to verify every governance requirement:

```text
test_01_client_supplied_priority_score_rejected_on_create (__main__.PriorityGovernanceTestSuite.test_01_client_supplied_priority_score_rejected_on_create)
Client sends priority_score=99, but system must derive it from facts. ... ok
test_02_client_supplied_priority_band_rejected_on_create (__main__.PriorityGovernanceTestSuite.test_02_client_supplied_priority_band_rejected_on_create)
Client sends priority_band='P1_CRITICAL', system must compute actual band. ... ok
test_03_client_priority_override_rejected_on_update (__main__.PriorityGovernanceTestSuite.test_03_client_priority_override_rejected_on_update)
Client attempts to PATCH priority_score=100 or priority_band='P1_CRITICAL'. ... ok
test_04_priority_determinism (__main__.PriorityGovernanceTestSuite.test_04_priority_determinism)
Identical operational facts must yield identical score, band, and breakdown across runs. ... ok
test_05_maintenance_subtype_criticality_baseline_points (__main__.PriorityGovernanceTestSuite.test_05_maintenance_subtype_criticality_baseline_points)
Verify baseline points per maintenance subtype. ... ok
test_06_defect_safety_severity_points (__main__.PriorityGovernanceTestSuite.test_06_defect_safety_severity_points)
Verify defect safety severity contribution. ... ok
test_07_traffic_impact_points (__main__.PriorityGovernanceTestSuite.test_07_traffic_impact_points)
Verify traffic impact contribution. ... ok
test_08_asset_condition_points (__main__.PriorityGovernanceTestSuite.test_08_asset_condition_points)
Verify asset condition contribution. ... ok
test_09_overdue_backlog_scaling (__main__.PriorityGovernanceTestSuite.test_09_overdue_backlog_scaling)
Verify overdue scaling is +2 per day capped at 20. ... ok
test_10_hdn_corridor_density_bonus (__main__.PriorityGovernanceTestSuite.test_10_hdn_corridor_density_bonus)
Verify corridor density weighting. ... ok
test_11_emergency_floor_min_95 (__main__.PriorityGovernanceTestSuite.test_11_emergency_floor_min_95)
Verify is_emergency=True establishes an immediate floor of 95 points. ... ok
test_12_non_admin_api_responses_contain_no_priority_fields (__main__.PriorityGovernanceTestSuite.test_12_non_admin_api_responses_contain_no_priority_fields)
Verify non-admin roles (DEPT_ENGINEER, SNT_OFFICER, TRD_ENGINEER, FIELD_CONTROLLER) receive no priority data. ... ok
test_13_admin_api_responses_contain_all_priority_fields (__main__.PriorityGovernanceTestSuite.test_13_admin_api_responses_contain_all_priority_fields)
Verify PLANNER_ADMIN receives full itemized priority metrics. ... ok
test_14_priority_does_not_auto_approve_requests (__main__.PriorityGovernanceTestSuite.test_14_priority_does_not_auto_approve_requests)
Even with maximum priority (Score 98), status remains PENDING_REVIEW. ... ok
test_15_priority_does_not_bypass_conflict_detection (__main__.PriorityGovernanceTestSuite.test_15_priority_does_not_bypass_conflict_detection)
A high priority task (Score 95) conflicting with another task on the same corridor & time is strictly flagged. ... ok

----------------------------------------------------------------------
Ran 15 tests in 0.062s

OK
```

### Cumulative Backend Verification Suite

| Test Suite | Purpose | Tests | Status |
| :--- | :--- | :--- | :--- |
| `test_priority_governance.py` | 15-Point Priority Governance Invariants | 15 | **PASSED** (15/15) |
| `test_railblock_audit_v3.py` | Railway Domain & CRIS/G&SR Audit Baseline | 17 | **PASSED** (17/17) |
| `test_railblock_remediation.py` | HITL State Machine, Conflicts & Guardrails | 6 | **PASSED** (6/6) |
| **Total Automated Tests** | **Comprehensive Regression & Compliance Suite** | **38** | **100% PASSED** |

---

## 5. Deployment Verification

1. **Database Schema**: PostgreSQL migration `0003_add_priority_governance_fields` successfully applied via Alembic.
2. **Backend Service**: Container `railblock-backend` healthy on port `8080` (`/health` returns `db_status: "connected"`).
3. **Frontend Service**: Vite bundle compiled with zero errors and deployed to Nginx container `railblock-frontend` on port `3000`.
