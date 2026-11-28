# RAILBLOCK: Scheduling Algorithm Specification & Comparative Architecture

**Document Version:** 4.0 (Research & Dual-Algorithm Architecture Edition)  
**Classification:** Decision-Support Algorithm Specification  

---

## 1. Algorithm Overview & Roles in RAILBLOCK

RAILBLOCK incorporates two distinct scheduling engines for complementary operational roles:

| Dimension | Engine A: ML-Assisted 2-Pass Greedy Scheduler | Engine B: OR-Tools CP-SAT Mathematical Solver |
| :--- | :--- | :--- |
| **Source Implementation** | `app/routers/optimization.py` | `app/services/cpsat_solver.py` & `scalable_scheduler.py` |
| **API Endpoint** | `POST /api/optimization/run` | `POST /api/optimization/trigger-event` / Scalable API |
| **Frontend Connection** | **Primary Interactive Scheduler** (Connected to UI) | **Cluster Solver & Asynchronous Re-Optimization** |
| **Algorithmic Class** | Heuristic Greedy with Multi-Constraint Packing | Exact Constraint Programming (Boolean Satisfiability) |
| **Optimality Guarantee** | **Feasible Local Heuristic** (NOT globally optimal) | **Globally Optimal** within cluster timeout bound |
| **Execution Latency** | Sub-second ($< 50$ ms for 100 requests) | Exact search ($0.5 - 5.0$ seconds per cluster) |
| **Research Paper Role** | Evaluated as the fast real-time interactive solver | Evaluated as the exact mathematical benchmark |

> [!NOTE]
> **Mathematical Property Distinction:** The 2-pass greedy scheduler produces a **feasible schedule satisfying all evaluated hard constraints**. It does **NOT** guarantee global mathematical optimality. The exact OR-Tools CP-SAT formulation guarantees mathematical optimality subject to solver timeout limits.

---

## 2. Algorithm 1: ML-Assisted 2-Pass Greedy Scheduler

### 2.1 Workflow Pipeline
1. **Parameter Estimation:** Each eligible maintenance task $t \in T$ is passed through the scikit-learn ML pipeline (`predict_maintenance_task`) to extract:
   - Predicted actual duration ($\hat{D}_i$)
   - 95th-percentile dynamic buffer ($\text{buf}_i$, in minutes)
   - Derived planning duration: $P_i = \hat{D}_i + \frac{\text{buf}_i}{60}$
   - Overrun risk probability ($\hat{R}_i \in [0, 100]$)
2. **Priority Ranking:** Tasks are sorted by composite priority:
   $$\text{score}_i = \text{priorityScore}_i + (0.1 \times \hat{R}_i)$$
   High-risk and safety-critical requests are prioritized for allocation into preferred night windows.
3. **Pass 1 (Timetable Window Matching):**
   - Iterates through registered timetable gap windows (`CorridorWindowDB`).
   - For each window of capacity $C_w$:
     - Filters tasks matching corridor and requested date.
     - **Capacity Invariant:** Rejects tasks where $P_i > C_w$ (prevents buffer truncation).
     - **Conflict Check:** Rejects tasks having active `ConflictDB` records or physical collisions with already-packed tasks.
     - Packs compatible tasks up to capacity $C_w$.
     - Computes bundled downtime savings if multi-departmental co-working is feasible.
4. **Pass 2 (Dynamic Night Window Synthesis):**
   - Tasks not allocated in Pass 1 are partitioned by corridor and date.
   - Compatible sub-groups (zero physical clashes) are allocated to standard non-suburban night slots (01:30 - 04:30, $C \le 4.0\text{h}$).
   - Any task whose planning duration exceeds maximum allowable duration is marked as **Unscheduled** with explicit diagnostic reasons.
5. **Independent Post-Validation:**
   - The completed block proposal is validated by `ScheduleValidator`.
   - If hard violations are detected, the status is set to `NEEDS_REVIEW` and controller warning is logged.

---

## 3. Algorithm 2: Google OR-Tools CP-SAT Mathematical CSP Formulation

The CP-SAT solver (`app/services/cpsat_solver.py`) models corridor block allocation as a mathematical constraint satisfaction problem using integer decision variables.

### 3.1 Sets and Parameters
- $T$: Set of maintenance task requests in corridor cluster.
- $W$: Available corridor windows $[W_{\text{start}}, W_{\text{end}}]$ in minutes from 00:00.
- $L$: Physical track lines (`UP Main`, `DN Main`, `UP Slow`, `DN Slow`, `3rd Line`).
- $R$: Shared on-track machines (`BCM`, `CSM`, `UNIMAT`, `TRT`, `Tower Wagon`).
- $P$: Scheduled train paths in Working Time Table (WTT).
- $D_i$: Required planning duration in minutes ($D_i = \lceil \hat{D}_i \times 60 \rceil + \text{buf}_i$).
- $p_i$: Task priority score ($1 \le p_i \le 100$).
- $r_i$: Predicted overrun risk percentage ($0 \le r_i \le 100$).

### 3.2 Decision Variables
- $x_i \in \{0, 1\}$: Binary variable indicating if task $i$ is scheduled.
- $S_i \in [W_{\text{start}}, W_{\text{end}} - D_i]$: Integer start time (minute of day).
- $E_i = S_i + D_i$: Integer end time.
- $I_i = \text{OptionalIntervalVar}(S_i, D_i, E_i, x_i)$: Interval variable representing track possession.

### 3.3 Hard Safety Constraints
1. **Physical Line Non-Overlap:**
   $$\text{NoOverlap}(\{I_i \mid \text{Line}_i = l, x_i = 1\}) \quad \forall l \in L$$
2. **Shared Machinery Non-Overlap:**
   $$\text{NoOverlap}(\{I_i \mid \text{Machine}_i = m, x_i = 1\}) \quad \forall m \in R \setminus \{\text{NONE}\}$$
3. **Train Path Clearance (15-Minute Headway):**
   For every train path with occupancy $[t_{\text{entry}}, t_{\text{exit}}]$ on line $l$:
   $$x_i = 1 \implies (E_i \le t_{\text{entry}} - 15) \lor (S_i \ge t_{\text{exit}} + 15)$$

### 3.4 Multi-Objective Function
$$\max \sum_{i \in T} \left( w_p \cdot p_i \cdot x_i - w_r \cdot r_i \cdot x_i \right)$$
Where $w_p = 100$ (priority weight) and $w_r = 15$ (overrun risk penalty).

### 3.5 Solver Status Reporting
The solver returns explicit CP-SAT status codes:
- `OPTIMAL`: Proven mathematical optimum.
- `FEASIBLE`: Valid feasible solution within time limit.
- `INFEASIBLE`: No constraint-satisfying allocation exists.
- `TIMEOUT`: Search reached time limit without proving optimality.

---

## 4. Scalability Architecture: Partitioned Cluster Solving

To scale to 10,000+ requests across all Indian Railways zones without combinatorial explosion, `ScalableRailwayScheduler` (`app/services/scalable_scheduler.py`) implements topological decomposition:
$$\text{Requests} \longrightarrow \bigcup_{c \in \text{Corridors}} \bigcup_{d \in \text{Dates}} \text{Cluster}(c, d)$$
Since track lines and maintenance possessions on disjoint corridors do not interact physically, each $\text{Cluster}(c, d)$ represents an independent mathematical sub-problem solved in parallel via `ThreadPoolExecutor`.
