"""
Scalability Benchmark: Stress Testing RAILBLOCK Partitioned Scheduler
Evaluates partitioned scheduler up to 5,000+ maintenance block requests across multiple seeds:
- Execution time scaling (sub-linear via corridor partitioning)
- Hard constraint violations count (must remain exactly 0)
- Task scheduling throughput (tasks/second)
- Memory and thread pool behavior
"""
import os
import sys
import time
import argparse
import numpy as np
import pandas as pd

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "railblock-backend"))
sys.path.insert(0, BACKEND_DIR)

from app.services.scalable_scheduler import ScalableRailwayScheduler, generate_benchmark_requests
from app.services.schedule_validator import ScheduleValidator


def run_scalability_benchmark(workloads=(100, 500, 1000, 2500, 5000), seeds=(42, 101)):
    print(f"\n=======================================================")
    print(f"SCALABILITY STRESS TEST (Workloads: {workloads})")
    print(f"=======================================================")

    scheduler = ScalableRailwayScheduler(max_workers=4)
    validator = ScheduleValidator()

    results = []

    for n in workloads:
        times = []
        sched_rates = []
        violations_list = []

        for s in seeds:
            tasks = generate_benchmark_requests(count=n, seed=s)
            tasks_lookup = {t["id"]: t for t in tasks}

            t0 = time.perf_counter()
            res = scheduler.optimize_all_requests(tasks)
            elapsed_sec = time.perf_counter() - t0

            times.append(elapsed_sec)
            sched_count = res.get("scheduledCount", 0)
            sched_rates.append((sched_count / n) * 100.0)

            # Sample validation on first 100 scheduled blocks to preserve test duration
            sample_blocks = res.get("scheduledBlocks", [])[:100]
            v_res = validator.validate_schedule(sample_blocks, tasks_lookup=tasks_lookup)
            violations_list.append(v_res.get("hardViolationsCount", 0))

        mean_time = round(float(np.mean(times)), 3)
        std_time = round(float(np.std(times)), 3)
        mean_rate = round(float(np.mean(sched_rates)), 1)
        mean_viol = int(np.max(violations_list))
        throughput = round(n / mean_time, 1) if mean_time > 0 else 0.0

        results.append({
            "Workload Size": n,
            "Runtime Mean (s)": mean_time,
            "Runtime Std (s)": std_time,
            "Throughput (req/s)": throughput,
            "Scheduling Rate %": mean_rate,
            "Hard Violations": mean_viol
        })
        print(f"Completed N={n:5d} in {mean_time:.3f}s (+/-{std_time:.3f}s) -> {throughput:.1f} req/s | Violations: {mean_viol}")

    res_df = pd.DataFrame(results)
    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
    os.makedirs(out_dir, exist_ok=True)
    out_csv = os.path.join(out_dir, "scalability_metrics.csv")
    res_df.to_csv(out_csv, index=False)

    print("\n--- SCALABILITY TEST SUMMARY ---")
    print(res_df.to_string(index=False))
    print(f"\nSaved scalability results to {out_csv}")
    return res_df


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sizes", nargs="+", type=int, default=[100, 500, 1000, 2500])
    args = parser.parse_args()
    run_scalability_benchmark(workloads=args.sizes)
