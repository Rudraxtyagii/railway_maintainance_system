"""
Academic Research Figure Generator for RAILBLOCK Publication
Adheres strictly to Anti-Vibecoding styling guidelines:
- Official Indian Railways Palette: Rail Navy (#071526), IR Saffron (#ea580c), Slate (#64748b), Emerald (#059669)
- No purple or neon gradients
- Clear axes, scientific labels, high DPI (300 dpi) for IEEE/Springer publication
"""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
FIGURES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "figures"))
os.makedirs(FIGURES_DIR, exist_ok=True)

# Official Railway Palette
COLOR_NAVY = "#071526"
COLOR_SAFFRON = "#ea580c"
COLOR_SLATE = "#475569"
COLOR_EMERALD = "#059669"
COLOR_RUBY = "#dc2626"
COLOR_STEEL = "#94a3b8"


def plot_ml_model_comparison():
    csv_path = os.path.join(RESULTS_DIR, "ml_metrics.csv")
    if not os.path.exists(csv_path):
        print("ml_metrics.csv not found; skipping plot.")
        return

    df = pd.read_csv(csv_path)
    fig, ax = plt.subplots(figsize=(9, 5), dpi=300)

    models = df["Model"].tolist()
    mae_vals = df["MAE (hours)"].tolist()
    rmse_vals = df["RMSE (hours)"].tolist()

    x = np.arange(len(models))
    width = 0.35

    rects1 = ax.bar(x - width/2, mae_vals, width, label="MAE (hours)", color=COLOR_NAVY)
    rects2 = ax.bar(x + width/2, rmse_vals, width, label="RMSE (hours)", color=COLOR_SAFFRON)

    ax.set_ylabel("Error Metric (hours)", fontsize=11, fontweight="bold")
    ax.set_title("Machine Learning Hold-out Error Comparison for Maintenance Duration", fontsize=12, fontweight="bold", pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels([m.replace(" Regressor", "").replace(" Baseline", "") for m in models], rotation=15, ha="right", fontsize=9)
    ax.legend(frameon=True)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    # Label bars
    for rect in rects1 + rects2:
        height = rect.get_height()
        ax.annotate(f"{height:.2f}h",
                    xy=(rect.get_x() + rect.get_width() / 2, height),
                    xytext=(0, 3), textcoords="offset points",
                    ha="center", va="bottom", fontsize=8)

    plt.tight_layout()
    out_png = os.path.join(FIGURES_DIR, "model_mae_rmse_comparison.png")
    plt.savefig(out_png)
    plt.close()
    print(f"Generated {out_png}")


def plot_scheduler_comparison():
    csv_path = os.path.join(RESULTS_DIR, "scheduler_metrics.csv")
    if not os.path.exists(csv_path):
        print("scheduler_metrics.csv not found; skipping plot.")
        return

    df = pd.read_csv(csv_path)
    fig, ax1 = plt.subplots(figsize=(9, 5), dpi=300)

    algos = [a.replace(" Scheduler", "").replace(" Optimization", "") for a in df["Algorithm"].tolist()]
    sched_rate = df["Scheduling Rate %"].tolist()
    runtimes = df["Runtime (ms)"].tolist()

    x = np.arange(len(algos))
    width = 0.4

    color1 = COLOR_NAVY
    ax1.set_ylabel("Scheduling Rate (%)", color=color1, fontsize=11, fontweight="bold")
    bars = ax1.bar(x, sched_rate, width, color=color1, label="Scheduling Rate %")
    ax1.tick_params(axis="y", labelcolor=color1)
    ax1.set_ylim(0, 105)
    ax1.grid(axis="y", linestyle="--", alpha=0.3)

    # Second axis for runtime
    ax2 = ax1.twinx()
    color2 = COLOR_SAFFRON
    ax2.set_ylabel("Execution Time (ms)", color=color2, fontsize=11, fontweight="bold")
    line = ax2.plot(x, runtimes, color=color2, marker="o", linewidth=2.5, markersize=8, label="Runtime (ms)")
    ax2.tick_params(axis="y", labelcolor=color2)

    ax1.set_xticks(x)
    ax1.set_xticklabels(algos, rotation=15, ha="right", fontsize=9)
    plt.title("Comparative Benchmark of Scheduling Algorithms on Identical Scenarios", fontsize=12, fontweight="bold", pad=12)

    plt.tight_layout()
    out_png = os.path.join(FIGURES_DIR, "scheduler_benchmark_comparison.png")
    plt.savefig(out_png)
    plt.close()
    print(f"Generated {out_png}")


def plot_ablation_results():
    csv_path = os.path.join(RESULTS_DIR, "ablation_metrics.csv")
    if not os.path.exists(csv_path):
        print("ablation_metrics.csv not found; skipping plot.")
        return

    df = pd.read_csv(csv_path)
    fig, ax = plt.subplots(figsize=(9, 5), dpi=300)

    labels = ["1. Baseline", "2. + Duration", "3. + Risk Prio", "4. + P95 Buffer", "5. Full Hybrid"]
    overrun_rates = df["Simulated Overrun Rate %"].tolist()

    bars = ax.bar(labels, overrun_rates, color=[COLOR_RUBY, "#f97316", "#eab308", COLOR_EMERALD, COLOR_NAVY], width=0.5)

    ax.set_ylabel("Simulated Block Overrun Rate (%)", fontsize=11, fontweight="bold")
    ax.set_title("Ablation Study: Progressive Reduction of Overrun Breaches via ML Components", fontsize=11, fontweight="bold", pad=12)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    for bar in bars:
        yval = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, yval + 1.0, f"{yval:.1f}%", ha="center", va="bottom", fontweight="bold", fontsize=9)

    plt.tight_layout()
    out_png = os.path.join(FIGURES_DIR, "ablation_overrun_reduction.png")
    plt.savefig(out_png)
    plt.close()
    print(f"Generated {out_png}")


def plot_scalability_curve():
    csv_path = os.path.join(RESULTS_DIR, "scalability_metrics.csv")
    if not os.path.exists(csv_path):
        print("scalability_metrics.csv not found; skipping plot.")
        return

    df = pd.read_csv(csv_path)
    fig, ax1 = plt.subplots(figsize=(8, 4.5), dpi=300)

    workloads = df["Workload Size"].tolist()
    runtimes = df["Runtime Mean (s)"].tolist()
    throughputs = df["Throughput (req/s)"].tolist()

    color1 = COLOR_NAVY
    ax1.plot(workloads, runtimes, marker="s", color=color1, linewidth=2.5, markersize=7, label="Runtime (s)")
    ax1.set_xlabel("Maintenance Requests Workload Size", fontsize=10, fontweight="bold")
    ax1.set_ylabel("Execution Time (seconds)", color=color1, fontsize=10, fontweight="bold")
    ax1.tick_params(axis="y", labelcolor=color1)
    ax1.grid(True, linestyle="--", alpha=0.4)

    ax2 = ax1.twinx()
    color2 = COLOR_EMERALD
    ax2.plot(workloads, throughputs, marker="^", color=color2, linewidth=2.5, markersize=7, linestyle="--", label="Throughput (req/s)")
    ax2.set_ylabel("Throughput (requests/sec)", color=color2, fontsize=10, fontweight="bold")
    ax2.tick_params(axis="y", labelcolor=color2)

    plt.title("RAILBLOCK Partitioned Optimization Engine Scalability Curve", fontsize=11, fontweight="bold", pad=12)
    plt.tight_layout()
    out_png = os.path.join(FIGURES_DIR, "scalability_curve.png")
    plt.savefig(out_png)
    plt.close()
    print(f"Generated {out_png}")


def plot_simulation_delay():
    csv_path = os.path.join(RESULTS_DIR, "simulation_metrics.csv")
    if not os.path.exists(csv_path):
        print("simulation_metrics.csv not found; skipping plot.")
        return

    df = pd.read_csv(csv_path)
    fig, ax = plt.subplots(figsize=(7, 4.5), dpi=300)

    strategies = ["Baseline\n(Zero Buffer)", "RAILBLOCK\n(P95 Dynamic Buffer)"]
    base_delay = float(df.loc[0, "Baseline (Deterministic Unbuffered)"])
    ml_delay = float(df.loc[0, "ML-Assisted (Conformalized P95 Buffer)"])
    delays = [base_delay, ml_delay]

    bars = ax.bar(strategies, delays, color=[COLOR_RUBY, COLOR_EMERALD], width=0.4)
    ax.set_ylabel("Mean Cascade Train Delay (minutes)", fontsize=10, fontweight="bold")
    ax.set_title("Discrete-Event Traffic Simulation: Impact of P95 Dynamic Safety Buffers", fontsize=11, fontweight="bold", pad=12)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h + 0.3, f"{h:.1f} mins", ha="center", va="bottom", fontweight="bold")

    plt.tight_layout()
    out_png = os.path.join(FIGURES_DIR, "delay_simulation_comparison.png")
    plt.savefig(out_png)
    plt.close()
    print(f"Generated {out_png}")


def generate_all_figures():
    print("Generating publication research figures...")
    plot_ml_model_comparison()
    plot_scheduler_comparison()
    plot_ablation_results()
    plot_scalability_curve()
    plot_simulation_delay()
    print("All figures generated successfully.")


if __name__ == "__main__":
    generate_all_figures()
