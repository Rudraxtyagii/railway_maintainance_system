"""
Master Experiment Runner for RAILBLOCK
Executes the full suite of reproducible research experiments in order:
1. train_models.py (ML duration regression benchmark)
2. evaluate_quantile_coverage.py (Quantile regression P95 coverage)
3. evaluate_risk_calibration.py (Calibrated overrun risk classification)
4. benchmark_schedulers.py (5-algorithm comparative benchmark)
5. ablation_study.py (Component-wise ablation evaluation)
6. scalability_test.py (Stress testing workloads up to 2500 requests)
7. railway_simulation.py (Discrete-event traffic delay simulation)
8. generate_figures.py (High-resolution publication figures)
"""
import os
import sys
import time
import subprocess
from datetime import datetime

EXPERIMENTS_DIR = os.path.dirname(os.path.abspath(__file__))
PYTHON_BIN = sys.executable


def run_experiment(script_name: str, args: list = None):
    args = args or []
    script_path = os.path.join(EXPERIMENTS_DIR, script_name)
    cmd = [PYTHON_BIN, script_path] + args
    print(f"\n{'='*70}")
    print(f"RUNNING: {script_name} {' '.join(args)}")
    print(f"START TIME: {datetime.utcnow().isoformat()}Z")
    print(f"{'='*70}")

    t0 = time.perf_counter()
    res = subprocess.run(cmd, capture_output=True, text=True)
    elapsed = time.perf_counter() - t0

    if res.returncode != 0:
        print(f"ERROR running {script_name} (exit code {res.returncode}):")
        print(res.stderr)
        return False
    else:
        print(res.stdout)
        print(f"COMPLETED in {elapsed:.2f} seconds.")
        return True


def main():
    print("="*70)
    print("RAILBLOCK RESEARCH EXPERIMENTAL BENCHMARK SUITE")
    print(f"Python interpreter: {PYTHON_BIN}")
    print(f"Timestamp: {datetime.utcnow().isoformat()}Z")
    print("="*70)

    start_all = time.perf_counter()

    scripts = [
        ("train_models.py", ["--samples", "2400"]),
        ("evaluate_quantile_coverage.py", ["--samples", "2400"]),
        ("evaluate_risk_calibration.py", ["--samples", "2400"]),
        ("benchmark_schedulers.py", ["--requests", "150"]),
        ("ablation_study.py", ["--requests", "120"]),
        ("scalability_test.py", ["--sizes", "100", "500", "1000", "2000"]),
        ("railway_simulation.py", ["--runs", "40"]),
        ("generate_figures.py", []),
    ]

    successes = 0
    for script, args in scripts:
        ok = run_experiment(script, args)
        if ok:
            successes += 1
        else:
            print(f"ABORTING suite due to failure in {script}")
            break

    total_time = time.perf_counter() - start_all
    print(f"\n{'='*70}")
    print(f"EXPERIMENT SUITE FINISHED: {successes}/{len(scripts)} scripts succeeded.")
    print(f"TOTAL EXECUTION TIME: {total_time:.2f} seconds ({total_time/60.0:.2f} minutes)")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
