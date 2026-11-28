"""
Scheduling Algorithm Comparative Benchmark
Compares five algorithms on IDENTICAL railway maintenance scenarios:
1. First-Come, First-Served (FCFS)
2. Priority-Based Greedy Scheduler
3. Deterministic Constraint-Based Greedy (No ML)
4. ML-Assisted Greedy Scheduler (v3.0)
5. Google OR-Tools CP-SAT Solver (Mathematical CSP)

All schedules are independently checked by ScheduleValidator.
"""
import os
import sys
import time
import argparse
import numpy as np
import pandas as pd
from typing import List, Dict, Any

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "railblock-backend"))
sys.path.insert(0, BACKEND_DIR)

from app.services.scalable_scheduler import generate_benchmark_requests
from app.services.conflict_detector import evaluate_two_tasks_conflict, normalize_line_name
from app.services.cpsat_solver import RailwayCPSATSolver
from app.services.schedule_validator import ScheduleValidator
from app.ml.pipeline import predict_maintenance_task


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


# -----------------------------------------------------------------------------
# Algorithm 1: First-Come, First-Served (FCFS)
# -----------------------------------------------------------------------------
def run_fcfs_scheduler(tasks: List[dict], windows: List[dict]) -> List[dict]:
    scheduled = []
    assigned_tids = set()

    for win in windows:
        cap = float(win["durationHours"])
        current_dur = 0.0
        packed = []
        for t in tasks:
            tid = t["id"]
            if tid in assigned_tids:
                continue
            if t.get("corridor") != win["corridor"]:
                continue
            req_d = float(t.get("durationHours", 2.0))
            if current_dur + req_d <= cap:
                current_dur += req_d
                packed.append(t)
                assigned_tids.add(tid)

        if packed:
            scheduled.append({
                "id": f"SCH-FCFS-{len(scheduled)+1:03d}",
                "corridor": win["corridor"],
                "date": win["date"],
                "line": packed[0].get("lineType", "UP Main"),
                "startTime": win["startTime"],
                "endTime": win["endTime"],
                "durationHours": round(current_dur, 2),
                "taskIds": [t["id"] for t in packed],
                "departments": list(set(t.get("department", "Engineering") for t in packed))
            })
    return scheduled


# -----------------------------------------------------------------------------
# Algorithm 2: Priority-Based Greedy
# -----------------------------------------------------------------------------
def run_priority_greedy_scheduler(tasks: List[dict], windows: List[dict]) -> List[dict]:
    # Sort strictly by priority score
    sorted_tasks = sorted(tasks, key=lambda t: int(t.get("priorityScore", 50)), reverse=True)
    scheduled = []
    assigned_tids = set()

    for win in windows:
        cap = float(win["durationHours"])
        current_dur = 0.0
        packed = []
        for t in sorted_tasks:
            tid = t["id"]
            if tid in assigned_tids:
                continue
            if t.get("corridor") != win["corridor"]:
                continue
            req_d = float(t.get("durationHours", 2.0))
            if current_dur + req_d <= cap:
                current_dur += req_d
                packed.append(t)
                assigned_tids.add(tid)

        if packed:
            scheduled.append({
                "id": f"SCH-PRIO-{len(scheduled)+1:03d}",
                "corridor": win["corridor"],
                "date": win["date"],
                "line": packed[0].get("lineType", "UP Main"),
                "startTime": win["startTime"],
                "endTime": win["endTime"],
                "durationHours": round(current_dur, 2),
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

    for win in windows:
        cap = float(win["durationHours"])
        packed = []
        for t in sorted_tasks:
            tid = t["id"]
            if tid in assigned_tids:
                continue
            if t.get("corridor") != win["corridor"]:
                continue
            req_d = float(t.get("durationHours", 2.0))
            if req_d > cap:
                continue
            # Physical conflict check against already packed tasks
            clash = False
            for existing in packed:
                c = evaluate_two_tasks_conflict(t, existing)
                if c and c.get("isHardConstraint", True):
                    clash = True
                    break
            if clash:
                continue
            packed.append(t)
            assigned_tids.add(tid)

        if packed:
            blk_dur = min(cap, max(float(t.get("durationHours", 2.0)) for t in packed))
            scheduled.append({
                "id": f"SCH-CGRD-{len(scheduled)+1:03d}",
                "corridor": win["corridor"],
                "date": win["date"],
                "line": packed[0].get("lineType", "UP Main"),
                "startTime": win["startTime"],
                "endTime": win["endTime"],
                "durationHours": round(blk_dur, 2),
                "taskIds": [t["id"] for t in packed],
                "departments": list(set(t.get("department", "Engineering") for t in packed))
            })
    return scheduled


# -----------------------------------------------------------------------------
# Algorithm 4: ML-Assisted Constraint Greedy (Deployed)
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

    for win in windows:
        cap = float(win["durationHours"])
        packed = []
        for t in sorted_tasks:
            tid = t["id"]
            if tid in assigned_tids:
                continue
            if t.get("corridor") != win["corridor"]:
                continue
            plan_d = task_ml[tid]["planDur"]
            if plan_d > cap:
                continue
            clash = False
            for existing in packed:
                c = evaluate_two_tasks_conflict(t, existing)
                if c and c.get("isHardConstraint", True):
                    clash = True
                    break
            if clash:
                continue
            packed.append(t)
            assigned_tids.add(tid)

        if packed:
            blk_dur = min(cap, max(task_ml[t["id"]]["planDur"] for t in packed))
            scheduled.append({
                "id": f"SCH-MLGRD-{len(scheduled)+1:03d}",
                "corridor": win["corridor"],
                "date": win["date"],
                "line": packed[0].get("lineType", "UP Main"),
                "startTime": win["startTime"],
                "endTime": win["endTime"],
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
    for win in windows:
        corr = win["corridor"]
        date = win["date"]
        corr_tasks = [t for t in tasks if t.get("corridor") == corr]
        if not corr_tasks:
            continue
        res = solver.solve_cluster(
            tasks=corr_tasks[:20],  # Bound cluster size for responsiveness
            available_windows=[win],
            corridor_code=corr,
            target_date=date,
            objective_mode="BALANCED"
        )
        scheduled.extend(res.get("scheduledBlocks", []))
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
        blocks = fn(tasks, windows)
        runtime_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        # Independent Validation
        v_res = validator.validate_schedule(blocks, tasks_lookup=tasks_lookup, registered_windows=windows)
        hard_violations = v_res.get("hardViolationsCount", 0)

        # Count scheduled tasks
        all_scheduled_tids = set()
        for b in blocks:
            for tid in b.get("taskIds", []):
                all_scheduled_tids.add(tid)

        scheduled_count = len(all_scheduled_tids)
        scheduling_rate = round((scheduled_count / len(tasks)) * 100.0, 1)

        # Compute window capacity utilization
        total_win_hours = sum(float(w["durationHours"]) for w in windows)
        used_hours = sum(float(b.get("durationHours", 0.0)) for b in blocks)
        utilization = round(min(100.0, (used_hours / total_win_hours) * 100.0), 1) if total_win_hours else 0.0

        results.append({
            "Algorithm": name,
            "Tasks Scheduled": scheduled_count,
            "Scheduling Rate %": scheduling_rate,
            "Corridor Utilization %": utilization,
            "Hard Violations": hard_violations,
            "Validation Status": v_res.get("validationStatus"),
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
    parser.add_argument("--requests", type=int, default=150)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    run_benchmark(request_count=args.requests, seed=args.seed)
