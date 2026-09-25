"""
Spatio-Temporal Railway Dataset Generator for ST-GNN Conflict Prediction
Generates structured Indian Railways corridor telemetry with node feature matrices:
  X in R^(N x T x F) where:
    N = 12 Stations/Nodes
    T = 8 Temporal steps (e.g. 30-min horizon preceding block)
    F = 6 Node features:
      1. Train Frequency (trains/hr)
      2. Track Occupancy Ratio [0, 1]
      3. Active Maintenance Blocks count
      4. Temporary Speed Restriction (TSR) severity [0, 1]
      5. Traction Power Isolation status (0 or 1)
      6. Weather Impedance Factor [1.0 to 1.8]
"""
import math
import random
from typing import Dict, List, Tuple
import numpy as np


from app.ml.st_gnn.graph_topology import NUM_NODES, NODE_INDEX_MAP


def generate_synthetic_st_dataset(
    num_samples: int = 2400,
    time_steps: int = 8,
    num_features: int = 6,
    random_seed: int = 42
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Generates realistic historical training samples.
    Returns:
      X: (samples, N, T, F) Spatio-temporal node feature tensors
      Y_conflict: (samples,) Binary conflict risk target (0 or 1)
      Y_delay: (samples,) Continuous cascade delay in minutes
    """
    np.random.seed(random_seed)
    random.seed(random_seed)

    X = np.zeros((num_samples, NUM_NODES, time_steps, num_features), dtype=np.float32)
    Y_conflict = np.zeros((num_samples,), dtype=np.float32)
    Y_delay = np.zeros((num_samples,), dtype=np.float32)

    for i in range(num_samples):
        # Sample contextual environmental scenario
        is_night_golden_window = random.random() < 0.35  # 01:00 - 04:30 slot
        weather_condition = random.choices(["Clear", "Monsoon", "Dense_Fog"], weights=[0.70, 0.18, 0.12])[0]
        weather_mult = 1.0 if weather_condition == "Clear" else (1.4 if weather_condition == "Monsoon" else 1.75)

        # Baseline train volume varies by node prominence (NDLS & GZB highest)
        for n_idx in range(NUM_NODES):
            is_hub = n_idx in (0, 5, 6, 8)  # NDLS, ANVT, SBB, GZB
            base_trains = (14.0 if is_hub else 6.0) * (0.3 if is_night_golden_window else 1.0)

            for t in range(time_steps):
                temporal_variation = 1.0 + 0.15 * math.sin(t * 0.8)
                trains = max(0.0, np.random.normal(base_trains * temporal_variation, 2.0))
                occupancy = min(1.0, max(0.05, (trains / 18.0) * (1.2 if is_hub else 0.8)))

                # Maintenance block injected at specific nodes
                active_blocks = 1.0 if (random.random() < (0.4 if is_night_golden_window else 0.12)) else 0.0
                tsr_severity = (random.uniform(0.3, 0.8) if active_blocks > 0 else 0.0)
                power_isolated = 1.0 if (active_blocks > 0 and random.random() < 0.5) else 0.0

                X[i, n_idx, t, 0] = trains / 20.0             # Normalized trains/hr
                X[i, n_idx, t, 1] = occupancy                  # Occupancy [0, 1]
                X[i, n_idx, t, 2] = active_blocks              # Maintenance presence
                X[i, n_idx, t, 3] = tsr_severity               # Speed restriction
                X[i, n_idx, t, 4] = power_isolated             # 25kV OHE isolation
                X[i, n_idx, t, 5] = weather_mult / 2.0         # Weather index

        # Compute Ground Truth Conflict & Delay using Railway Network Physics
        # Conflict triggers when high occupancy overlaps with maintenance on bottle-neck corridors
        hub_occupancies = [X[i, h, -1, 1] for h in (0, 6, 8)]  # NDLS, SBB, GZB latest step
        mean_hub_occ = float(np.mean(hub_occupancies))
        has_block_active = float(np.sum(X[i, :, :, 2])) > 0
        has_power_isolation = float(np.sum(X[i, :, :, 4])) > 0

        # Physical conflict likelihood formulation
        conflict_logit = (
            -2.6
            + 3.8 * mean_hub_occ
            + 1.8 * (1.0 if has_block_active else 0.0)
            + 1.2 * (1.0 if has_power_isolation else 0.0)
            + 1.4 * (weather_mult - 1.0)
            - (2.0 if is_night_golden_window else 0.0)
        )
        prob = 1.0 / (1.0 + np.exp(-conflict_logit))
        conflict_label = 1.0 if prob > 0.45 else 0.0

        # Continuous cascade delay propagation in minutes
        if conflict_label == 1.0:
            delay_mins = float(np.random.gamma(shape=3.5, scale=8.0 * weather_mult))
            delay_mins = min(delay_mins, 90.0)
        else:
            delay_mins = float(np.random.exponential(scale=3.0))

        Y_conflict[i] = conflict_label
        Y_delay[i] = round(delay_mins, 1)

    return X, Y_conflict, Y_delay
