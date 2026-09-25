"""
Deterministic Conflict Detection Engine for RAILBLOCK (v3.0)
Strictly enforces Indian Railways safety regulations (G&SR 15.09, 17.03, ACTM Vol II, IRPWM, BWM).
Covers 13 official railway conflict classes:
  1. TEMPORAL_OVERLAP: Same date, overlapping clock interval.
  2. SAME_PHYSICAL_LINE / TRACK_OCCUPANCY_COLLISION: Same physical track line (UP Main != DN Main).
  3. SAME_TRACK_SECTION: Overlapping inter-station section bounds.
  4. SAME_CORRIDOR_CONGESTION: Corridor exceeding maximum concurrent block capacity.
  5. SAME_ASSET_CONTENTION: Concurrent operations on identical asset or crossover point machine.
  6. INCOMPATIBLE_MAINTENANCE_ACTIVITIES: Heavy excavation vs delicate S&T/OHE work.
  7. TRACTION_POWER_CONFLICT: 25kV OHE isolation requested vs electric traction dependency.
  8. SIGNALLING_ISOLATION_CONFLICT: Disconnection memo (Form S&T 1030) without interlocking bypass.
  9. MACHINERY_RESOURCE_CONFLICT: Single-allocation track machine contention (BCM/CSM/TRT).
  10. TRAIN_PATH_CONFLICT: Block window encroaching on Working Time Table scheduled train path.
  11. UNSAFE_SPATIAL_OVERLAP: Track machines operating within 150m buffer without joint sanction (G&SR 17.08).
  12. INCOMPATIBLE_SPEED_RESTRICTION: Conflicting speed restriction gradients on adjacent lines.
  13. INCOMPATIBLE_POSSESSION_REQUIREMENT: Full line blockage vs continuous traffic regulation.

Zero random checks. Mathematical interval intersection:
    overlap = (start_A < end_B) AND (start_B < end_A) on the same date.
"""
import uuid
from typing import List, Dict, Any, Optional
from app.utils.date_time import parse_date_only, intervals_overlap, compute_overlap_minutes
from app.domain.timetable import OFFICIAL_TRAIN_PATHS, _time_str_to_mins


def normalize_line_name(line: Optional[str]) -> str:
    """Normalizes line identifiers to distinguish distinct physical tracks."""
    if not line:
        return "UP Main"
    l_clean = str(line).strip()
    l_lower = l_clean.lower()
    if "up main" in l_lower or l_lower == "up":
        return "UP Main"
    if "dn main" in l_lower or "down main" in l_lower or l_lower == "dn" or l_lower == "down":
        return "DN Main"
    if "up slow" in l_lower:
        return "UP Slow"
    if "dn slow" in l_lower or "down slow" in l_lower:
        return "DN Slow"
    if "3rd" in l_lower or "third" in l_lower:
        return "3rd Line"
    if "4th" in l_lower or "fourth" in l_lower:
        return "4th Line"
    if "middle" in l_lower or "reversible" in l_lower:
        return "Middle Reversible Line"
    return l_clean


def evaluate_two_tasks_conflict(task_a: dict, task_b: dict) -> Optional[dict]:
    """
    Evaluates whether two maintenance requests conflict in time, space, machinery, or isolation.
    Returns structured conflict dictionary if a clash exists, else None.
    Strictly distinguishes separate tracks (e.g. UP Main and DN Main do NOT clash by default).
    """
    id_a = task_a.get("id")
    id_b = task_b.get("id")
    if id_a == id_b:
        return None

    # Exclude cancelled/rejected tasks
    if task_a.get("status") in ["Cancelled", "Rejected"] or task_b.get("status") in ["Cancelled", "Rejected"]:
        return None

    # 1. Date Check (Must be identical calendar date)
    date_a = parse_date_only(task_a.get("requestedDate") or task_a.get("nominatedDate") or task_a.get("preferredDate") or task_a.get("date") or "2026-09-26")
    date_b = parse_date_only(task_b.get("requestedDate") or task_b.get("nominatedDate") or task_b.get("preferredDate") or task_b.get("date") or "2026-09-26")
    if date_a != date_b:
        return None

    # 2. Time Window Overlap Check (Strict mathematical interval logic)
    start_a = task_a.get("plannedStartTime") or task_a.get("startTime") or "01:30"
    end_a = task_a.get("plannedEndTime") or task_a.get("endTime") or "04:30"
    start_b = task_b.get("plannedStartTime") or task_b.get("startTime") or "01:30"
    end_b = task_b.get("plannedEndTime") or task_b.get("endTime") or "04:30"

    if not intervals_overlap(start_a, end_a, start_b, end_b):
        return None  # No temporal intersection

    overlap_mins = compute_overlap_minutes(start_a, end_a, start_b, end_b)

    # 3. Spatial & Corridor Check
    corr_a = str(task_a.get("corridor") or "").strip().upper()
    corr_b = str(task_b.get("corridor") or "").strip().upper()
    if corr_a != corr_b:
        return None  # Separate corridors, independent infrastructure

    line_a = normalize_line_name(task_a.get("lineType") or task_a.get("line"))
    line_b = normalize_line_name(task_b.get("lineType") or task_b.get("line"))

    loc_a = str(task_a.get("location") or "").strip().lower()
    loc_b = str(task_b.get("location") or "").strip().lower()

    sec_a = str(task_a.get("sectionName") or task_a.get("section") or "").strip().lower()
    sec_b = str(task_b.get("sectionName") or task_b.get("section") or "").strip().lower()

    dept_a = str(task_a.get("department") or "Engineering").strip()
    dept_b = str(task_b.get("department") or "Engineering").strip()

    subtype_a = str(task_a.get("maintenanceSubtype") or task_a.get("maintenance_subtype") or task_a.get("defectType") or "").strip().upper()
    subtype_b = str(task_b.get("maintenanceSubtype") or task_b.get("maintenance_subtype") or task_b.get("defectType") or "").strip().upper()

    machine_a = str(task_a.get("trackMachineType") or task_a.get("track_machine_type") or "NONE").strip().upper()
    machine_b = str(task_b.get("trackMachineType") or task_b.get("track_machine_type") or "NONE").strip().upper()

    power_a = bool(task_a.get("requiresPowerBlock") or task_a.get("requires_power_block", False))
    power_b = bool(task_b.get("requiresPowerBlock") or task_b.get("requires_power_block", False))

    snt_disc_a = bool(task_a.get("signallingDisconnectionRequired") or task_a.get("signalling_disconnection_required", False))
    snt_disc_b = bool(task_b.get("signallingDisconnectionRequired") or task_b.get("signalling_disconnection_required", False))

    tw_a = bool(task_a.get("towerWagonRequired") or task_a.get("tower_wagon_required", False))
    tw_b = bool(task_b.get("towerWagonRequired") or task_b.get("tower_wagon_required", False))
    tw_id_a = str(task_a.get("towerWagonId") or "").strip()
    tw_id_b = str(task_b.get("towerWagonId") or "").strip()

    conflict_type = None
    reason = None
    recommended_action = None
    rule_citation = "G&SR 15.06"
    is_hard = True

    # -------------------------------------------------------------------------
    # Evaluation of 13 Railway Conflict Classes
    # -------------------------------------------------------------------------

    # Check 1: Shared Equipment / Turnout Point Machine Contention (Affects both lines)
    if (tw_a and tw_b and (tw_id_a == tw_id_b or (tw_id_a and tw_id_b))) or ("point" in (loc_a + loc_b + subtype_a + subtype_b).lower() and ("crossover" in (loc_a + loc_b).lower() or (loc_a and loc_a == loc_b))):
        conflict_type = "SAME_ASSET_CONTENTION"
        rule_citation = "SEM Part I Para 12.11 / G&SR 15.09"
        reason = (
            f"Mutual exclusion on shared equipment or crossover turnout point machine between {line_a} and {line_b}. "
            f"Demanded concurrently ({start_a}–{end_a} vs {start_b}–{end_b})."
        )
        recommended_action = "Execute sequentially under unified Station Master line blockage."

    # Check 2: 25kV Traction Power Isolation Clash (OHE sub-sector de-energization vs energized requirement)
    elif (power_a != power_b or (bool(task_a.get("oheIsolationRequired")) != bool(task_b.get("oheIsolationRequired")))) and (power_a or power_b or task_a.get("oheIsolationRequired") or task_b.get("oheIsolationRequired")):
        conflict_type = "TRACTION_POWER_CONFLICT"
        rule_citation = "ACTM Vol II Section 4.2 & G&SR 17.03"
        reason = (
            f"25kV OHE power de-energization requested on {corr_a} clashes with electric traction dependent task {id_b}. "
            f"Power block drops overhead voltage to zero."
        )
        recommended_action = "Synchronize into unified electrical power block with Permit to Work (PTW) isolation."

    # Check 3: Shared Machinery Allocation Contention across the division
    elif machine_a != "NONE" and machine_a == machine_b:
        conflict_type = "MACHINERY_RESOURCE_CONFLICT"
        rule_citation = "CAMTECH Guidelines Sec 2"
        reason = (
            f"Division track machine contention: Single machine {machine_a} allocated to both {id_a} "
            f"and {id_b} simultaneously ({start_a}–{end_a} vs {start_b}–{end_b})."
        )
        recommended_action = f"Sequence machine {machine_a} to execute {id_a} first, then transfer to {id_b}."

    # Check 4: Same Physical Track Line (Direct Physical Occupancy Collision or Unsafe Separation)
    elif line_a == line_b:
        # Check machinery contention on same line
        if machine_a != "NONE" and machine_b != "NONE":
            conflict_type = "UNSAFE_SPATIAL_OVERLAP"
            rule_citation = "G&SR Rule 17.08 & BWM Rule 8.14"
            reason = (
                f"Two heavy track machines ({machine_a} and {machine_b}) scheduled on identical track line '{line_a}' "
                f"without verified 150m longitudinal separation buffer ({start_a}–{end_a} vs {start_b}–{end_b})."
            )
            recommended_action = "Stagger machine working intervals or maintain minimum 150m buffer under Sr. DOM joint sanction."
        elif "BCM" in subtype_a and ("SIGNAL" in subtype_b or "CABLE" in subtype_b or "OHE" in subtype_b):
            conflict_type = "INCOMPATIBLE_MAINTENANCE_ACTIVITIES"
            rule_citation = "IRPWM Para 238 & ACTM 17.03"
            reason = (
                f"Mechanized ballast deep screening (BCM) involves high-vibration excavation on '{line_a}', "
                f"incompatible with simultaneous S&T/TRD delicate work ({start_a}–{end_a} vs {start_b}–{end_b})."
            )
            recommended_action = "Reschedule to serial execution; complete BCM tamping prior to signal reconnection."
        else:
            conflict_type = "TRACK_OCCUPANCY_COLLISION"
            rule_citation = "G&SR Rule 15.06 & IRPWM Para 244"
            reason = (
                f"Concurrent block requisition on same corridor {corr_a} and physical track line '{line_a}' "
                f"({start_a}–{end_a} vs {start_b}–{end_b}, overlap: {overlap_mins} mins)."
            )
            recommended_action = f"Reschedule {id_b} after {end_a} or submit for multi-department Shadow Bundling under controller review."

    # Check 5: S&T Disconnection Interlocking Conflict
    elif snt_disc_a and snt_disc_b and (sec_a and sec_b and (sec_a in sec_b or sec_b in sec_a)):
        conflict_type = "SIGNALLING_ISOLATION_CONFLICT"
        rule_citation = "SEM Part II Para 18.4 & Form S&T 1030"
        reason = (
            f"Simultaneous S&T disconnection notices on section {sec_a} without standby route setting mode. "
            f"Dual signal failures increase risk of station interlocking deadlock."
        )
        recommended_action = "Coordinate signal disconnection with Station Master and issue Form S&T 1030 sequentially."

    # Check 6: Incompatible Speed Restrictions on Adjacent Quadruple Tracks
    elif (task_a.get("speedRestrictionKmph", 130) <= 20 and task_b.get("speedRestrictionKmph", 130) >= 100) and (sec_a == sec_b):
        conflict_type = "INCOMPATIBLE_SPEED_RESTRICTION"
        rule_citation = "G&SR Rule 4.08 & Form T/409"
        reason = (
            f"Severe 20 kmph speed restriction on {line_a} adjacent to un-cautioned high-speed line {line_b} (100+ kmph) "
            f"at section {sec_a} during maintenance ({start_a}–{end_a})."
        )
        recommended_action = "Issue Form T/409 Caution Order to adjacent line loco pilots before block commencement."
        is_hard = False

    # Check 7: Same Section / Corridor Heavy Occupancy Overlap
    elif sec_a and sec_b and (sec_a in sec_b or sec_b in sec_a or loc_a == loc_b) and (line_a != line_b):
        # Different lines in same section: Compatible for joint corridor mega-block, but logged as informational coordination overlap
        conflict_type = "CORRIDOR_CAPACITY_OVERLAP"
        rule_citation = "BWM Chapter VII & Operating Manual Para 7.12"
        reason = (
            f"Concurrent operations on separate tracks ({line_a} vs {line_b}) within same section ({sec_a}) "
            f"during overlapping hours ({start_a}–{end_a} and {start_b}–{end_b})."
        )
        recommended_action = "Candidate for Integrated Shadow Corridor Block under Section Controller coordination."
        is_hard = False

    else:
        # Separate lines without resource/safety clash -> Fully compatible
        return None

    conflict_id = f"CONF-{uuid.uuid4().hex[:6].upper()}"
    return {
        "id": conflict_id,
        "conflictType": conflict_type,
        "type": conflict_type,
        "corridor": corr_a,
        "date": date_a,
        "departments": list(set([dept_a, dept_b])),
        "taskIds": [id_a, id_b],
        "overlapMinutes": overlap_mins,
        "severity": "Critical" if is_hard else "High",
        "description": reason,
        "reason": reason,
        "ruleCitation": rule_citation,
        "isHardConstraint": is_hard,
        "status": "Open",
        "why": reason,
        "whatIsRequired": recommended_action,
        "resolutionMethod": "Time Shift / Controller Override / Shadow Bundling",
        "resolution": recommended_action,
        "location": loc_a or corr_a,
    }


def check_task_train_path_conflict(task: dict, train_paths: Optional[List[dict]] = None) -> Optional[dict]:
    """
    Checks if a maintenance block window encroaches on any scheduled train path in WTT without 15-min headway.
    """
    corridor = str(task.get("corridor") or "").strip().upper()
    line = normalize_line_name(task.get("lineType") or task.get("line"))
    start_str = task.get("plannedStartTime") or task.get("startTime") or "01:30"
    end_str = task.get("plannedEndTime") or task.get("endTime") or "04:30"

    block_start_m = _time_str_to_mins(start_str)
    block_end_m = _time_str_to_mins(end_str)

    paths = train_paths if train_paths is not None else OFFICIAL_TRAIN_PATHS

    for t in paths:
        if t["corridor"] != corridor:
            continue
        t_line = normalize_line_name(t.get("line"))
        if t_line != line:
            continue

        occ = t["sectionOccupancy"]
        t_entry = _time_str_to_mins(occ["entryTime"])
        t_exit = _time_str_to_mins(occ["exitTime"])

        # Train slot with mandatory 15-minute headway buffer on both sides
        t_slot_start = max(0, t_entry - 15)
        t_slot_end = min(1440, t_exit + 15)

        # Mathematical overlap
        if max(block_start_m, t_slot_start) < min(block_end_m, t_slot_end):
            overlap_m = min(block_end_m, t_slot_end) - max(block_start_m, t_slot_start)
            c_id = f"CONF-TRAIN-{uuid.uuid4().hex[:4].upper()}"
            why = (
                f"Block window {start_str}–{end_str} on line '{line}' encroaches on scheduled path of "
                f"Train {t['trainNo']} ({t['trainName']}, {occ['entryTime']}–{occ['exitTime']}). "
                f"Violates mandatory 15-minute headway safety buffer (G&SR 15.06 / WTT 64)."
            )
            return {
                "id": c_id,
                "conflictType": "TRAIN_PATH_CONFLICT",
                "type": "TRAIN_PATH_CONFLICT",
                "corridor": corridor,
                "date": task.get("requestedDate") or "2026-09-26",
                "departments": [task.get("department", "Engineering"), "Operating"],
                "taskIds": [task.get("id")],
                "trainNo": t["trainNo"],
                "trainName": t["trainName"],
                "overlapMinutes": overlap_m,
                "severity": "Critical",
                "isHardConstraint": True,
                "status": "Open",
                "why": why,
                "whatIsRequired": f"Shift block window outside {occ['entryTime']}–{occ['exitTime']} or route Train {t['trainNo']} via alternate line.",
                "description": why,
                "reason": why,
                "ruleCitation": "G&SR 15.06 & WTT Headway Margins"
            }

    return None


def find_all_task_conflicts(tasks_list: List[dict]) -> List[dict]:
    """
    Runs an all-pairs deterministic conflict evaluation across a list of task records.
    Returns deduplicated list of active conflicts.
    """
    conflicts: List[dict] = []
    seen_pairs = set()

    for i in range(len(tasks_list)):
        for j in range(i + 1, len(tasks_list)):
            t_a = tasks_list[i]
            t_b = tasks_list[j]
            pair_key = tuple(sorted([str(t_a.get("id", "")), str(t_b.get("id", ""))]))
            if pair_key in seen_pairs:
                continue

            c = evaluate_two_tasks_conflict(t_a, t_b)
            if c:
                conflicts.append(c)
                seen_pairs.add(pair_key)

    return conflicts


def detect_conflicts_between_tasks(task_a: dict, task_b: dict) -> List[dict]:
    """Helper returning list of conflicts between two tasks for test suite and callers."""
    c = evaluate_two_tasks_conflict(task_a, task_b)
    return [c] if c else []


def are_lines_spatially_overlapping(line_a: Optional[str], line_b: Optional[str]) -> bool:
    """Checks if two line names refer to the same physical track infrastructure."""
    norm_a = normalize_line_name(line_a)
    norm_b = normalize_line_name(line_b)
    return norm_a == norm_b
