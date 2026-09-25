# RAILBLOCK v3.0 Conflict Detection Engine Specification
## Formal Rules, Mathematical Overlap Intervals & Safety Resolutions for 13 Railway Conflict Classes

---

## 1. Engine Architecture & Mathematical Overlap Formula

The RAILBLOCK v3.0 Conflict Engine evaluates task requests pair-wise and against real Working Time Table (WTT No. 64) train movements. 

### 1.1 Temporal Overlap Interval
Two operations $A$ and $B$ scheduled on intervals $[S_A, E_A]$ and $[S_B, E_B]$ have a temporal overlap if and only if:
$$\Delta t_{\text{overlap}}(A, B) = \max\Big(0, \min(E_A, E_B) - \max(S_A, S_B)\Big) > 0$$

If $\Delta t_{\text{overlap}} = 0$, tasks do not overlap temporally, but may still produce a buffer conflict if:
$$\min(|S_A - E_B|, |S_B - E_A|) < H_{\text{buffer}}$$
where $H_{\text{buffer}} = 15\text{ minutes}$ for trains or $150\text{ metres}$ spatial clearance between track machines under IRITM BWM Rule 8.14.

---

## 2. Specification of the 13 Railway Conflict Classes

```
                          [Temporal Overlap Detected]
                                       │
     ┌─────────────────────────────────┼────────────────────────────────┐
     ▼                                 ▼                                ▼
[Spatial & Line Clashes]    [Traction & Power Clashes]      [Resource & Plant Clashes]
• TRACK_OCCUPANCY_COLLISION • TRACTION_POWER_CONFLICT       • SAME_ASSET_CONTENTION
• TRAIN_PATH_HEADWAY_VIOL   • SIGNALLING_DISCONNECTION_VIOL • MACHINERY_RESOURCE_CONFLICT
• UNSAFE_SPATIAL_OVERLAP    • INCOMPATIBLE_MAINT_ACTIVITIES • CREW_REST_HOURS_VIOLATION
• ADJACENT_LINE_SAFETY                                      • ROLLING_STOCK_TRANSIT_DEADLOCK
• SPEED_RESTRICTION_BUFFER                                  • WEATHER_VISIBILITY_RESTRICTION
```

---

### Class 1: `TRACK_OCCUPANCY_COLLISION`
- **Severity:** `HARD` (Absolute Blocker)
- **Regulatory Citation:** G&SR Rule 15.06 & IRPWM Para 244
- **Trigger Condition:** Two distinct unbundled maintenance tasks $A$ and $B$ request track possession on the exact same physical line $L_A = L_B$ within the same corridor block section during overlapping time ($\Delta t_{\text{overlap}} > 0$).
- **Safety Hazard:** Direct collision hazard of men and machinery on unblocked track.
- **Resolution Protocol:** Prohibit simultaneous execution. Reschedule one task to an alternate available corridor window or serialize work under single departmental possession.

---

### Class 2: `TRAIN_PATH_HEADWAY_VIOLATION`
- **Severity:** `HARD` (Absolute Blocker)
- **Regulatory Citation:** Northern Railway WTT No. 64 & IR Operating Manual Para 7.12
- **Trigger Condition:** A maintenance block interval $[S_{\text{task}}, E_{\text{task}}]$ overlaps or infringes upon the safe headway interval $[t_{\text{arr}}^p - H_{\text{min}}, t_{\text{dep}}^p + H_{\text{min}}]$ of any scheduled passenger, mail/express, or freight train $p$.
- **Safety Hazard:** Train approaching active work party, risk of derailment or catastrophic collision.
- **Resolution Protocol:** Move maintenance block into nighttime non-suburban corridor gap (01:30–04:30 hrs). If no window exists with $\ge 15\text{ min}$ buffer, emit `DATA_INSUFFICIENT_FOR_SCHEDULING`.

---

### Class 3: `UNSAFE_SPATIAL_OVERLAP`
- **Severity:** `HARD` (Absolute Blocker)
- **Regulatory Citation:** G&SR Rule 17.08 & IRITM Block Working Manual Rule 8.14
- **Trigger Condition:** Two heavy on-track machines (e.g. BCM and CSM) are scheduled on the same track line $L_A = L_B$ during overlapping hours without an attested longitudinal buffer:
  $$|X_A - X_B| < 150\text{ metres}$$
- **Safety Hazard:** Tail-end collision between self-propelled track maintenance machines during shunting or work runs.
- **Resolution Protocol:** Impose minimum $150\text{ metre}$ longitudinal separation under joint supervision of Section Engineer (P-Way) or sequence operations sequentially.

---

### Class 4: `TRACTION_POWER_CONFLICT`
- **Severity:** `HARD` (Absolute Blocker)
- **Regulatory Citation:** AC Traction Manual (ACTM) Vol II Section 4.2 & G&SR Rule 17.03
- **Trigger Condition:** Task $A$ requires 25kV OHE de-energization (`requiresPowerBlock = True`), while concurrent Task $B$ on the same electrical section requires energized overhead line (or involves electric locomotive transit).
- **Safety Hazard:** Electrocution of personnel working on de-energized OHE or sudden stranding of electric traction stock.
- **Resolution Protocol:** Synchronize tasks into a single coordinated electrical power block with verified Permit to Work (PTW) isolation and discharge earthing.

---

### Class 5: `SIGNALLING_DISCONNECTION_VIOLATION`
- **Severity:** `HARD` (Absolute Blocker)
- **Regulatory Citation:** Signal Engineering Manual (SEM) Part I Para 12.11 & 18.4 (Form S&T 1030)
- **Trigger Condition:** S&T maintenance requiring point machine / track circuit disconnection is scheduled concurrently with active train movements or without formal Station Master line clearance.
- **Safety Hazard:** Interlocking bypass, signals falsely showing 'Proceed', point motor shifting under rolling stock.
- **Resolution Protocol:** Issue official Disconnection Notice (Form S&T 1030) to Station Master; lock signals to 'Danger' before block commencement.

---

### Class 6: `SAME_ASSET_CONTENTION`
- **Severity:** `HARD` (Absolute Blocker)
- **Regulatory Citation:** G&SR Rule 15.09 & SEM Para 12.11
- **Trigger Condition:** Multiple departments request possession of the exact same physical asset simultaneously (e.g. Crossover Point 104, Level Crossing Gate No. 22, or a specific Tower Wagon `TW-DELHI-01`).
- **Safety Hazard:** Uncoordinated physical manipulation of points or signals leading to derailment.
- **Resolution Protocol:** Designate lead coordinating department; execute sequential maintenance within a unified Station Master block grant.

---

### Class 7: `CREW_REST_HOURS_VIOLATION`
- **Severity:** `SOFT` (Resolvable Warning)
- **Regulatory Citation:** Railway Servants (Hours of Work and Period of Rest) Rules (HOER 2005)
- **Trigger Condition:** Maintenance machine operators or tower wagon crew scheduled without statutory rest intervals ($> 12\text{ hours}$ continuous duty or $< 8\text{ hours}$ rest period).
- **Safety Hazard:** Operator fatigue causing human error, missed signals, or operational accidents.
- **Resolution Protocol:** Reassign machine shift to relief crew or stagger block start time by $\ge 2\text{ hours}$.

---

### Class 8: `ROLLING_STOCK_TRANSIT_DEADLOCK`
- **Severity:** `HARD` (Absolute Blocker)
- **Regulatory Citation:** IRITM Block Working Manual Rule 7.02
- **Trigger Condition:** Block grant traps an on-track machine or material rake between two locked block stations without an exit crossover route.
- **Safety Hazard:** Inability to clear the block section within sanctioned time, causing severe domino delays to mainline traffic.
- **Resolution Protocol:** Verify dispatch and reception line clear routes with adjacent block stations prior to block sanction.

---

### Class 9: `ADJACENT_LINE_SAFETY_BREACH`
- **Severity:** `HARD` (Absolute Blocker)
- **Regulatory Citation:** G&SR Rule 15.06(4) & IRPWM Para 244
- **Trigger Condition:** Heavy deep ballast cleaning (BCM) or crane slew operation on `UP Main` infringes upon standard moving dimensions (SMD) of the adjacent `DN Main` track while trains run on `DN Main` at normal speed ($130\text{ km/h}$).
- **Safety Hazard:** Physical infringement and aerodynamic suction hazard between track machines and passing express trains.
- **Resolution Protocol:** Issue Caution Order (Form T/409) restricting adjacent line speed to $30\text{ km/h}$ or impose simultaneous shadow blockage of adjacent line.

---

### Class 10: `SPEED_RESTRICTION_BUFFER_CLASH`
- **Severity:** `SOFT` (Resolvable Warning)
- **Regulatory Citation:** IRPWM Para 308
- **Trigger Condition:** Multiple consecutive temporary speed restrictions (TSR) scheduled on the same section without sufficient acceleration recovery length between them ($< 2.0\text{ km}$ separation).
- **Safety Hazard:** Locomotive braking system degradation and cumulative train schedule bunching.
- **Resolution Protocol:** Stagger civil engineering work locations across alternate days to maintain minimum $5.0\text{ km}$ spacing between TSRs.

---

### Class 11: `MACHINERY_RESOURCE_CONFLICT`
- **Severity:** `HARD` (Absolute Blocker)
- **Regulatory Citation:** CAMTECH Track Machine Maintenance Guidelines Section 2
- **Trigger Condition:** A specific track machine (e.g. `BCM-01`, `CSM-02`) is allocated to two different tasks in the same division during overlapping timeframes.
- **Safety Hazard:** Double allocation of high-value national railway assets.
- **Resolution Protocol:** Sequence machine execution sequentially, factoring in inter-station travel speed ($40\text{ km/h}$) and setup time.

---

### Class 12: `INCOMPATIBLE_MAINTENANCE_ACTIVITIES`
- **Severity:** `HARD` (Absolute Blocker)
- **Regulatory Citation:** IRPWM Para 238 & ACTM Vol II Section 17.03
- **Trigger Condition:** Mechanized deep ballast screening (BCM) scheduled concurrently on the same track with S&T signalling cable laying or delicate optical fibre splicing.
- **Safety Hazard:** Excavating cutters slicing through signalling cables, destroying electronic interlocking circuits.
- **Resolution Protocol:** Enforce strict serial dependency: Complete BCM ballast screening and track stabilization first; execute signal recabling and bonding subsequently.

---

### Class 13: `WEATHER_VISIBILITY_SAFETY_RESTRICTION`
- **Severity:** `SOFT` (Resolvable Warning)
- **Regulatory Citation:** G&SR Rule 3.61 (Foggy Weather Train Operations)
- **Trigger Condition:** High-speed track machine transit or rail welding scheduled during dense fog visibility ($< 150\text{ metres}$) without detonator protection.
- **Safety Hazard:** Inability to spot warning hand flags and detonators in thick fog.
- **Resolution Protocol:** Deploy fog signalmen with detonators at $270\text{ m}$ and $540\text{ m}$ from work site; cap machine speed to $15\text{ km/h}$. `[SYSTEM-DESIGNED HEURISTIC]`

---

## 3. Human-in-the-Loop Governance Enforcement

- **Strict Approval Guardrail:** If ANY `HARD` conflict remains open on a schedule, the RAILBLOCK frontend strictly disables the approval button and displays:
  $$\text{"APPROVAL LOCKED: OPEN HARD CONFLICTS DETECTED"}$$
- **Controller Action:** Only an authorized Section Controller / Sr. DOM can review resolved conflicts and supply a digital signature to authorize block execution.
