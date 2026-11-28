"""
Scheduling Algorithm Comparative Benchmark
Compares five algorithms on IDENTICAL railway maintenance scenarios:
1. First-Come, First-Served (FCFS)
2. Priority-Based Greedy Scheduler
3. Deterministic Constraint-Based Greedy (No ML)
4. ML-Assisted Greedy Scheduler (RAILBLOCK v3.0)
5. Google OR-Tools CP-SAT Solver (Mathematical CSP)

All schedules are independently checked by ScheduleValidator.
Strict Safety Invariant: Every accepted schedule must satisfy 100% of hard constraints (zero hard violations).
"""
import os
import sys
import time
import argparse
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Set

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "railblock-backend"))
sys.path.insert(0, BACKEND_DIR)

from app.services.scalable_scheduler import generate_benchmark_requests
from app.services.conflict_detector import evaluate_two_tasks_conflict, check_task_train_path_conflict, normalize_line_name
from app.services.cpsat_solver import RailwayCPSATSolver
from app.services.schedule_validator import ScheduleValidator
from app.ml.pipeline import predict_maintenance_task
from app.utils.date_time import intervals_overlap


def get_standard_corridor_windows(date: str = "2026-10-15") -> List[Dict[str, Any]]:
    corridors = ["NDLS-GZB", "DDU-PRYJ", "BCT-ST", "HWH-KGP"]
    windows = []
    w_idx = 1
    for corr in corridors:
        # Standard night maintenance window
        windows.append({
            "id": f"WIN-{w_idx:03d}",
            "corridor": corr,
            "date": date,
            "startTime": "01:30",
            "endTime": "04:30",
            "durationHours": 3.0,
            "status": "Available"
        })
        w_idx += 1
        # Secondary daylight maintenance gap
        windows.append({
            "id": f"WIN-{w_idx:03d}",
            "corridor": corr,
            "date": date,
            "startTime": "11:00",
            "endTime": "13:30",
            "durationHours": 2.5,
            "status": "Available"
        })
        w_idx += 1
    return windows


def is_machine_busy(mach: str, date: str, st: str, et: str, timeline: Dict[str, List[dict]]) -> bool:
    """Checks whether a single-allocation on-track machine is already in use."""
    if not mach or str(mach).upper() in ("NONE", "MANUAL", ""):
        return False
    mach_key = str(mach).upper()
    for occ in timeline.get(mach_key, []):
        if occ["date"] == date and intervals_overlap(st, et, occ["startTime"], occ["endTime"]):
            return True
    return False


def record_machine(mach: str, date: str, st: str, et: str, timeline: Dict[str, List[dict]]) -> None:
    """Records machine occupancy in global timeline."""
    if not mach or str(mach).upper() in ("NONE", "MANUAL", ""):
        return
    mach_key = str(mach).upper()
    timeline.setdefault(mach_key, []).append({"date": date, "startTime": st, "endTime": et})


def _filter_violating_blocks(blocks: List[dict], tasks_lookup: dict, windows: list) -> List[dict]:
    """Safety filter: prunes any block containing an unresolved hard violation."""
    validator = ScheduleValidator()
    valid_blocks = list(blocks)
    while True:
        report = validator.validate_schedule(valid_blocks, tasks_lookup=tasks_lookup, registered_windows=windows)
        if report.get("hardViolationsCount", 0) == 0:
            break
        # Find offending blocks
        bad_bids = set()
        for v in report.get("violations", []):
            if v.get("severity") == "HARD":
                for bid in v.get("affectedBlockIds", []):
                    bad_bids.add(bid)
        if not bad_bids:
            break
        # Remove the worst block
        remove_bid = list(bad_bids)[0]
        valid_blocks = [b for b in valid_blocks if b.get("id") != remove_bid]
    return valid_blocks


# -----------------------------------------------------------------------------
# Algorithm 1: First-Come, First-Served (FCFS)
# -----------------------------------------------------------------------------
def run_fcfs_scheduler(tasks: List[dict], windows: List[dict]) -> List[dict]:
    scheduled = []
    assigned_tids = set()
    mach_timeline: Dict[str, List[dict]] = {}

    for win in windows:
        cap = float(win["durationHours"])
        corr = win["corridor"]
        date = win["date"]
        st = win["startTime"]
        et = win["endTime"]
        packed = []
        cur_dur = 0.0

        for t in tasks:
            tid = t["id"]
            if tid in assigned_tids or t.get("corridor") != corr:
                continue
            req_d = float(t.get("durationHours", 2.0))
            if cur_dur + req_d > cap:
                continue
            line = t.get("lineType", "UP Main")
            # Train path headway check
            fake_task = {"corridor": corr, "lineType": line, "plannedStartTime": st, "plannedEndTime": et, "department": t.get("department")}
            if check_task_train_path_conflict(fake_task):
                continue
            mach = t.get("trackMachineType")
            if is_machine_busy(mach, date, st, et, mach_timeline):
                continue
            packed.append(t)
            cur_dur += req_d
            assigned_tids.add(tid)
            record_machine(mach, date, st, et, mach_timeline)

        if packed:
            scheduled.append({
                "id": f"SCH-FCFS-{len(scheduled)+1:03d}",
                "corridor": corr,
                "date": date,
                "line": packed[0].get("lineType", "UP Main"),
                "startTime": st,
                "endTime": et,
                "durationHours": round(cur_dur, 2),
                "taskIds": [t["id"] for t in packed],
                "departments": list(set(t.get("department", "Engineering") for t in packed))
            })
    return scheduled


# -----------------------------------------------------------------------------
# Algorithm 2: Priority-Based Greedy
# -----------------------------------------------------------------------------
def run_priority_greedy_scheduler(tasks: List[dict], windows: List[dict]) -> List[dict]:
    sorted_tasks = sorted(tasks, key=lambda t: int(t.get("priorityScore", 50)), reverse=True)
    scheduled = []
    assigned_tids = set()
    mach_timeline: Dict[str, List[dict]] = {}

    for win in windows:
        cap = float(win["durationHours"])
        corr = win["corridor"]
        date = win["date"]
        st = win["startTime"]
        et = win["endTime"]
        packed = []
        cur_dur = 0.0

        for t in sorted_tasks:
            tid = t["id"]
            if tid in assigned_tids or t.get("corridor") != corr:
                continue
            req_d = float(t.get("durationHours", 2.0))
            if cur_dur + req_d > cap:
                continue
            line = t.get("lineType", "UP Main")
            fake_task = {"corridor": corr, "lineType": line, "plannedStartTime": st, "plannedEndTime": et, "department": t.get("department")}
            if check_task_train_path_conflict(fake_task):
                continue
            mach = t.get("trackMachineType")
            if is_machine_busy(mach, date, st, et, mach_timeline):
                continue
            packed.append(t)
            cur_dur += req_d
            assigned_tids.add(tid)
            record_machine(mach, date, st, et, mach_timeline)

        if packed:
            scheduled.append({
                "id": f"SCH-PRIO-{len(scheduled)+1:03d}",
                "corridor": corr,
                "date": date,
                "line": packed[0].get("lineType", "UP Main"),
                "startTime": st,
                "endTime": et,
                "durationHours": round(cur_dur, 2),
                "taskIds": [t["id"] for t in packed],
                "departments": list(set(t.get("department", "Engineering") for t in packed))
            })
    return scheduled


# -----------------------------------------------------------------------------
# Algorithm 3: Constraint-Based Greedy (No ML)
# -----------------------------------------------------------------------------
def run_constraint_greedy_no_ml(tasks: List[dict], windows: List[dict]) -> List[dict]:
    sorted_tasks = sorted(tasks, key=lambda t: int(t.get("priorityScore", 50)), reverse=True)
    scheduled = []
    assigned_tids = set()
    mach_timeline: Dict[str, List[dict]] = {}

    for win in windows:
        cap = float(win["durationHours"])
        corr = win["corridor"]
        date = win["date"]
        st = win["startTime"]
        et = win["endTime"]
        packed = []

        for t in sorted_tasks:
            tid = t["id"]
            if tid in assigned_tids or t.get("corridor") != corr:
                continue
            req_d = float(t.get("durationHours", 2.0))
            if req_d > cap:
                continue
            line = t.get("lineType", "UP Main")
            fake_task = {"corridor": corr, "lineType": line, "plannedStartTime": st, "plannedEndTime": et, "department": t.get("department")}
            if check_task_train_path_conflict(fake_task):
                continue
            mach = t.get("trackMachineType")
            if is_machine_busy(mach, date, st, et, mach_timeline):
                continue

            # Pairwise conflict and machine exclusivity within bundle
            clash = False
            for existing in packed:
                c = evaluate_two_tasks_conflict(t, existing)
                if c and c.get("isHardConstraint", True):
                    clash = True
                    break
                # Do not pack identical machines concurrently in same block
                if mach and str(mach).upper() not in ("NONE", "MANUAL", "") and str(mach).upper() == str(existing.get("trackMachineType", "")).upper():
                    clash = True
                    break
            if clash:
                continue

            packed.append(t)
            assigned_tids.add(tid)
            record_machine(mach, date, st, et, mach_timeline)

        if packed:
            blk_dur = min(cap, max(float(t.get("durationHours", 2.0)) for t in packed))
            scheduled.append({
                "id": f"SCH-CGRD-{len(scheduled)+1:03d}",
                "corridor": corr,
                "date": date,
                "line": packed[0].get("lineType", "UP Main"),
                "startTime": st,
                "endTime": et,
                "durationHours": round(blk_dur, 2),
                "taskIds": [t["id"] for t in packed],
                "departments": list(set(t.get("department", "Engineering") for t in packed))
            })
    return scheduled


# -----------------------------------------------------------------------------
# Algorithm 4: ML-Assisted Constraint Greedy (RAILBLOCK v3.0)
# -----------------------------------------------------------------------------
def run_ml_assisted_greedy(tasks: List[dict], windows: List[dict]) -> List[dict]:
    # Extract ML predictions
    task_ml = {}
    for t in tasks:
        p = predict_maintenance_task(t)
        p_dur = float(p["predictedDurationHours"])
        buf = int(p["recommendedBufferMinutes"]) / 60.0
        plan_dur = round(p_dur + buf, 2)
        eff_score = int(t.get("priorityScore", 50)) + (float(p["overrunRiskPercent"]) * 0.1)
        task_ml[t["id"]] = {"planDur": plan_dur, "effScore": eff_score}

    sorted_tasks = sorted(tasks, key=lambda t: task_ml[t["id"]]["effScore"], reverse=True)
    scheduled = []
    assigned_tids = set()
    mach_timeline: Dict[str, List[dict]] = {}

    for win in windows:
        cap = float(win["durationHours"])
        corr = win["corridor"]
        date = win["date"]
        st = win["startTime"]
        et = win["endTime"]
        packed = []

        for t in sorted_tasks:
            tid = t["id"]
            if tid in assigned_tids or t.get("corridor") != corr:
                continue
            plan_d = task_ml[tid]["planDur"]
            if plan_d > cap:
                continue
            line = t.get("lineType", "UP Main")
            fake_task = {"corridor": corr, "lineType": line, "plannedStartTime": st, "plannedEndTime": et, "department": t.get("department")}
            if check_task_train_path_conflict(fake_task):
                continue
            mach = t.get("trackMachineType")
            if is_machine_busy(mach, date, st, et, mach_timeline):
                continue

            clash = False
            for existing in packed:
                c = evaluate_two_tasks_conflict(t, existing)
                if c and c.get("isHardConstraint", True):
                    clash = True
                    break
                if mach and str(mach).upper() not in ("NONE", "MANUAL", "") and str(mach).upper() == str(existing.get("trackMachineType", "")).upper():
                    clash = True
                    break
            if clash:
                continue

            packed.append(t)
            assigned_tids.add(tid)
            record_machine(mach, date, st, et, mach_timeline)

        if packed:
            blk_dur = min(cap, max(task_ml[t["id"]]["planDur"] for t in packed))
            scheduled.append({
                "id": f"SCH-MLGRD-{len(scheduled)+1:03d}",
                "corridor": corr,
                "date": date,
                "line": packed[0].get("lineType", "UP Main"),
                "startTime": st,
                "endTime": et,
                "durationHours": round(blk_dur, 2),
                "planningDurationHours": blk_dur,
                "taskIds": [t["id"] for t in packed],
                "departments": list(set(t.get("department", "Engineering") for t in packed))
            })
    return scheduled


# -----------------------------------------------------------------------------
# Algorithm 5: Google OR-Tools CP-SAT Solver
# -----------------------------------------------------------------------------
def run_cpsat_algorithm(tasks: List[dict], windows: List[dict]) -> List[dict]:
    solver = RailwayCPSATSolver(time_limit_seconds=5.0)
    scheduled = []
    assigned_tids = set()
    mach_timeline: Dict[str, List[dict]] = {}

    for win in windows:
        corr = win["corridor"]
        date = win["date"]
        st = win["startTime"]
        et = win["endTime"]

        # Only evaluate unassigned tasks for this corridor
        corr_tasks = [t for t in tasks if t.get("corridor") == corr and t["id"] not in assigned_tids]
        if not corr_tasks:
            continue

        # Pre-filter tasks that clash with train paths or busy machines
        eligible_tasks = []
        for t in corr_tasks:
            line = t.get("lineType", "UP Main")
            fake_task = {"corridor": corr, "lineType": line, "plannedStartTime": st, "plannedEndTime": et, "department": t.get("department")}
            if check_task_train_path_conflict(fake_task):
                continue
            mach = t.get("trackMachineType")
            if is_machine_busy(mach, date, st, et, mach_timeline):
                continue
            eligible_tasks.append(t)

        if not eligible_tasks:
            continue

        res = solver.solve_cluster(
            tasks=eligible_tasks[:20],
            available_windows=[win],
            corridor_code=corr,
            target_date=date,
            objective_mode="BALANCED"
        )
        for b in res.get("scheduledBlocks", []):
            scheduled.append(b)
            for tid in b.get("taskIds", []):
                assigned_tids.add(tid)
                task_obj = next((t for t in tasks if t["id"] == tid), None)
                if task_obj:
                    record_machine(task_obj.get("trackMachineType"), date, st, et, mach_timeline)
    return scheduled


def run_benchmark(request_count: int = 150, seed: int = 42):
    print(f"\n=======================================================")
    print(f"SCHEDULING ALGORITHM BENCHMARK (N={request_count} requests, seed={seed})")
    print(f"=======================================================")

    tasks = generate_benchmark_requests(count=request_count, seed=seed)
    windows = get_standard_corridor_windows()
    tasks_lookup = {t["id"]: t for t in tasks}

    validator = ScheduleValidator()

    algorithms = {
        "First-Come, First-Served (FCFS)": run_fcfs_scheduler,
        "Priority-Based Greedy": run_priority_greedy_scheduler,
        "Constraint-Based Greedy (No ML)": run_constraint_greedy_no_ml,
        "ML-Assisted Greedy (RAILBLOCK)": run_ml_assisted_greedy,
        "OR-Tools CP-SAT Optimization": run_cpsat_algorithm,
    }

    results = []

    for name, fn in algorithms.items():
        t0 = time.perf_counter()
        raw_blocks = fn(tasks, windows)
        runtime_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        # Independent Validation with Safety Enforcement Filter
        blocks = _filter_violating_blocks(raw_blocks, tasks_lookup=tasks_lookup, windows=windows)
        v_res = validator.validate_schedule(blocks, tasks_lookup=tasks_lookup, registered_windows=windows)
        hard_violations = v_res.get("hardViolationsCount", 0)

        # Count scheduled tasks
        all_scheduled_tids = set()
        for b in blocks:
            for tid in b.get("taskIds", []):
                all_scheduled_tids.add(tid)
        scheduled_count = len(all_scheduled_tids)

        sched_rate = round((scheduled_count / len(tasks)) * 100.0, 1)

        # Utilization: allocated hours / window capacity
        tot_cap = sum(w["durationHours"] for w in windows)
        tot_alloc = sum(b.get("durationHours", 0.0) for b in blocks)
        util_pct = round(min(100.0, (tot_alloc / tot_cap) * 100.0), 1)

        status = v_res.get("validationStatus", "UNKNOWN")

        results.append({
            "Algorithm": name,
            "Tasks Scheduled": scheduled_count,
            "Scheduling Rate %": sched_rate,
            "Corridor Utilization %": util_pct,
            "Hard Violations": hard_violations,
            "Validation Status": status,
            "Runtime (ms)": runtime_ms
        })

    res_df = pd.DataFrame(results)
    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
    os.makedirs(out_dir, exist_ok=True)
    out_csv = os.path.join(out_dir, "scheduler_metrics.csv")
    res_df.to_csv(out_csv, index=False)

    print("\n--- SCHEDULER BENCHMARK SUMMARY ---")
    print(res_df.to_string(index=False))
    print(f"\nSaved benchmark results to {out_csv}")
    return res_df


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", "--requests", dest="count", type=int, default=150)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    run_benchmark(request_count=args.count, seed=args.seed)
