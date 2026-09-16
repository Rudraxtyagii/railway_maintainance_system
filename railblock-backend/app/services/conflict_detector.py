"""
Deterministic Conflict Detection Engine for RAILBLOCK (v3.0)
Strictly enforces Indian Railways safety regulations (G&SR 15.09, 17.03, ACTM & IRPWM).
Zero random checks, mathematical interval intersection:
    overlap = (start_A < end_B) AND (start_B < end_A) on the same date.
"""
import uuid
from typing import List, Dict, Any, Optional
from app.utils.date_time import parse_date_only, intervals_overlap, compute_overlap_minutes


def evaluate_two_tasks_conflict(task_a: dict, task_b: dict) -> Optional[dict]:
    """
    Evaluates whether two maintenance requests conflict in time, space, or isolation.
    Returns structured conflict dictionary if a clash exists, else None.
    """
    id_a = task_a.get("id")
    id_b = task_b.get("id")
    if id_a == id_b:
        return None

    # Exclude cancelled/rejected tasks
    if task_a.get("status") in ["Cancelled", "Rejected"] or task_b.get("status") in ["Cancelled", "Rejected"]:
        return None

    # 1. Date Check (Must be identical calendar date)
    date_a = parse_date_only(task_a.get("requestedDate") or task_a.get("nominatedDate") or task_a.get("preferredDate"))
    date_b = parse_date_only(task_b.get("requestedDate") or task_b.get("nominatedDate") or task_b.get("preferredDate"))
    if date_a != date_b:
        return None

    # 2. Time Window Overlap Check (Strict mathematical interval logic)
    start_a = task_a.get("plannedStartTime") or "01:30"
    end_a = task_a.get("plannedEndTime") or "04:30"
    start_b = task_b.get("plannedStartTime") or "01:30"
    end_b = task_b.get("plannedEndTime") or "04:30"

    if not intervals_overlap(start_a, end_a, start_b, end_b):
        return None  # No temporal intersection (e.g. 10:00-12:00 and 12:00-14:00 do not overlap)

    overlap_mins = compute_overlap_minutes(start_a, end_a, start_b, end_b)

    # 3. Spatial & Resource Check
    corr_a = str(task_a.get("corridor") or "").strip().upper()
    corr_b = str(task_b.get("corridor") or "").strip().upper()
    if corr_a != corr_b:
        return None  # Separate corridors, no spatial clash

    line_a = str(task_a.get("lineType") or "UP Main").strip()
    line_b = str(task_b.get("lineType") or "UP Main").strip()

    loc_a = str(task_a.get("location") or "").strip().lower()
    loc_b = str(task_b.get("location") or "").strip().lower()

    sec_a = str(task_a.get("sectionName") or "").strip().lower()
    sec_b = str(task_b.get("sectionName") or "").strip().lower()

    dept_a = str(task_a.get("department") or "Engineering").strip()
    dept_b = str(task_b.get("department") or "Engineering").strip()

    power_a = bool(task_a.get("requiresPowerBlock", False))
    power_b = bool(task_b.get("requiresPowerBlock", False))

    conflict_type = None
    reason = None
    recommended_action = None

    # Case 1: Same track line on same corridor with overlapping window (Physical Occupancy Collision)
    if line_a.lower() == line_b.lower() or "main" in (line_a.lower() + line_b.lower()):
        conflict_type = "TRACK_OCCUPANCY_COLLISION"
        reason = (
            f"Overlapping block window on same corridor {corr_a} and line '{line_a}' "
            f"({start_a}–{end_a} vs {start_b}–{end_b}, overlap: {overlap_mins} mins)."
        )
        recommended_action = (
            f"Shift one block window so they operate serially (e.g. set {id_b} after {end_a}), "
            f"or submit for multi-department Shadow Bundling under controller review."
        )

    # Case 2: Same section/asset contention
    elif sec_a and sec_b and (sec_a in sec_b or sec_b in sec_a or loc_a == loc_b):
        conflict_type = "SECTION_ASSET_CONTENTION"
        reason = (
            f"Concurrent operations on same corridor section ({sec_a}) during overlapping hours "
            f"({start_a}–{end_a} vs {start_b}–{end_b})."
        )
        recommended_action = f"Stagger execution times by at least 15-minute safety buffer."

    # Case 3: 25kV Traction Power Isolation Conflict
    elif power_a or power_b:
        conflict_type = "POWER_ISOLATION_CLASH"
        reason = (
            f"25kV OHE de-energization requested on {corr_a} overlaps with concurrent track operation. "
            f"Electric traction cannot operate during power block."
        )
        recommended_action = "Synchronize into unified electrical power block with Permit to Work (PTW) isolation."

    # Case 4: General Corridor Timetable Window Overlap
    else:
        conflict_type = "CORRIDOR_CAPACITY_OVERLAP"
        reason = (
            f"Multiple maintenance teams requested corridor {corr_a} concurrently ({start_a}–{end_a} and {start_b}–{end_b})."
        )
        recommended_action = "Bundle compatible maintenance activities or reschedule to alternative night slot."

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
        "severity": "Critical" if conflict_type == "TRACK_OCCUPANCY_COLLISION" else "High",
        "description": reason,
        "reason": reason,
        "status": "Open",
        "resolutionMethod": "Time Shift / Controller Override / Shadow Bundling",
        "resolution": recommended_action,
        "location": loc_a or corr_a,
    }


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
            pair_key = tuple(sorted([t_a.get("id", ""), t_b.get("id", "")]))
            if pair_key in seen_pairs:
                continue

            c = evaluate_two_tasks_conflict(t_a, t_b)
            if c:
                conflicts.append(c)
                seen_pairs.add(pair_key)

    return conflicts
