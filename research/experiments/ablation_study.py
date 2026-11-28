"""
Ablation Study: Quantifying the Value of ML Components in Railway Maintenance Scheduling
Systematically activates components to isolate individual and combined impact:
1. Baseline Scheduler: Deterministic greedy (Raw requested duration, no ML, no buffer)
2. + Duration Prediction: GBR actual duration regressor (mitigates under-estimation)
3. + Risk-Weighted Priority: Soft priority bonus based on calibrated overrun risk
4. + Dynamic P95 Safety Buffer: Conformalized quantile regression safety margins
5. Full Hybrid Architecture: Duration + P95 Buffer + Overrun Risk + Shadow Bundling

Safety Invariant: Ground-truth durations are generated independently with realistic stochastic variance,
frozen identically across all ablation variants (unbiased holdout comparison).
"""
import os
import sys
import argparse
import numpy as np
import pandas as pd
from typing import List, Dict, Any

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "railblock-backend"))
sys.path.insert(0, BACKEND_DIR)

from app.services.scalable_scheduler import generate_benchmark_requests
from app.services.conflict_detector import evaluate_two_tasks_conflict, check_task_train_path_conflict
from app.ml.pipeline import predict_maintenance_task
from app.utils.date_time import intervals_overlap


def is_machine_busy(mach: str, date: str, st: str, et: str, timeline: Dict[str, List[dict]]) -> bool:
    if not mach or str(mach).upper() in ("NONE", "MANUAL", ""):
        return False
    mach_key = str(mach).upper()
    for occ in timeline.get(mach_key, []):
        if occ["date"] == date and intervals_overlap(st, et, occ["startTime"], occ["endTime"]):
            return True
    return False


def record_machine(mach: str, date: str, st: str, et: str, timeline: Dict[str, List[dict]]) -> None:
    if not mach or str(mach).upper() in ("NONE", "MANUAL", ""):
        return
    mach_key = str(mach).upper()
    timeline.setdefault(mach_key, []).append({"date": date, "startTime": st, "endTime": et})


def run_ablation_experiment(request_count: int = 120, seed: int = 42):
    print(f"\n=======================================================")
    print(f"ABLATION STUDY: COMPONENT CONTRIBUTIONS (N={request_count}, seed={seed})")
    print(f"=======================================================")

    tasks = generate_benchmark_requests(count=request_count, seed=seed)

    # Standard corridor windows
    corridors = ["NDLS-GZB", "DDU-PRYJ", "BCT-ST", "HWH-KGP"]
    windows = [
        {"id": f"WIN-{i+1}", "corridor": c, "date": "2026-10-15", "startTime": "01:30", "endTime": "04:30", "durationHours": 3.0}
        for i, c in enumerate(corridors)
    ]

    # Pre-compute predictions for fair timing
    predictions = {t["id"]: predict_maintenance_task(t) for t in tasks}

    # Generate unbiased, frozen ground-truth execution durations across all configurations
    rng = np.random.RandomState(seed)
    ground_truth_durations = {}
    for t in tasks:
        req_dur = float(t.get("durationHours", 2.0))
        # Realistic log-normal execution duration variance
        stoch_factor = float(rng.lognormal(mean=0.03, sigma=0.12))
        ground_truth_durations[t["id"]] = round(max(0.5, req_dur * stoch_factor), 2)

    configurations = [
        {"name": "1. Baseline (Raw Duration, No ML, No Buffer)", "use_pred_dur": False, "use_risk_prio": False, "use_buffer": False, "use_bundling": False},
        {"name": "2. + Duration Regressor Only", "use_pred_dur": True, "use_risk_prio": False, "use_buffer": False, "use_bundling": False},
        {"name": "3. + Risk-Weighted Priority", "use_pred_dur": True, "use_risk_prio": True, "use_buffer": False, "use_bundling": False},
        {"name": "4. + Dynamic P95 Buffer", "use_pred_dur": True, "use_risk_prio": True, "use_buffer": True, "use_bundling": False},
        {"name": "5. Full Hybrid Architecture (+ Shadow Bundling)", "use_pred_dur": True, "use_risk_prio": True, "use_buffer": True, "use_bundling": True},
    ]

    results = []

    for cfg in configurations:
        # Determine priority ordering
        if cfg["use_risk_prio"]:
            sorted_tasks = sorted(
                tasks,
                key=lambda t: int(t.get("priorityScore", 50)) + float(predictions[t["id"]]["overrunRiskPercent"]) * 0.1,
                reverse=True
            )
        else:
            sorted_tasks = sorted(tasks, key=lambda t: int(t.get("priorityScore", 50)), reverse=True)

        assigned_tids = set()
        scheduled_blocks = []
        downtime_saved = 0.0
        overrun_breaches = 0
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

                p = predictions[tid]
                base_d = float(p["predictedDurationHours"]) if cfg["use_pred_dur"] else float(t.get("durationHours", 2.0))
                buf_d = (int(p["recommendedBufferMinutes"]) / 60.0) if cfg["use_buffer"] else 0.0
                task_plan_dur = base_d + buf_d

                if task_plan_dur > cap:
                    continue

                # Train path clearance
                line = t.get("lineType", "UP Main")
                fake_task = {"corridor": corr, "lineType": line, "plannedStartTime": st, "plannedEndTime": et, "department": t.get("department")}
                if check_task_train_path_conflict(fake_task):
                    continue

                # Machine exclusivity check
                mach = t.get("trackMachineType")
                if is_machine_busy(mach, date, st, et, mach_timeline):
                    continue

                # Conflict check
                clash = False
                for existing_task, _ in packed:
                    c = evaluate_two_tasks_conflict(t, existing_task)
                    if c and c.get("isHardConstraint", True):
                        clash = True
                        break
                    if mach and str(mach).upper() not in ("NONE", "MANUAL", "") and str(mach).upper() == str(existing_task.get("trackMachineType", "")).upper():
                        clash = True
                        break
                if clash:
                    continue

                if not cfg["use_bundling"] and len(packed) >= 1:
                    # Single-task per window mode
                    break

                packed.append((t, task_plan_dur))
                assigned_tids.add(tid)
                record_machine(mach, date, st, et, mach_timeline)

            if packed:
                max_dur = min(cap, max(dur for _, dur in packed))
                sum_dur = sum(dur for _, dur in packed)
                if len(packed) > 1 and cfg["use_bundling"]:
                    downtime_saved += max(0.0, sum_dur - max_dur)

                # Evaluate against frozen ground-truth executed duration
                for t_item, dur_allocated in packed:
                    true_needed = ground_truth_durations[t_item["id"]]
                    if true_needed > dur_allocated:
                        overrun_breaches += 1

                scheduled_blocks.append(packed)

        total_scheduled = len(assigned_tids)
        breach_rate = round((overrun_breaches / total_scheduled) * 100.0, 1) if total_scheduled else 0.0

        results.append({
            "Ablation Configuration": cfg["name"],
            "Tasks Scheduled": total_scheduled,
            "Scheduling Rate %": round((total_scheduled / len(tasks)) * 100.0, 1),
            "Simulated Overrun Rate %": breach_rate,
            "Downtime Saved (hours)": round(downtime_saved, 2)
        })

    res_df = pd.DataFrame(results)
    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
    os.makedirs(out_dir, exist_ok=True)
    out_csv = os.path.join(out_dir, "ablation_metrics.csv")
    res_df.to_csv(out_csv, index=False)

    print("\n--- ABLATION STUDY RESULTS ---")
    print(res_df.to_string(index=False))
    print(f"\nSaved ablation results to {out_csv}")
    return res_df


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", "--requests", dest="count", type=int, default=120)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    run_ablation_experiment(request_count=args.count, seed=args.seed)
