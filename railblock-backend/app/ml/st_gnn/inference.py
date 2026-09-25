"""
ST-GNN Real-Time Inference Service
Provides sub-5ms neural conflict prediction, network congestion propagation analysis,
and station-level risk heatmaps for candidate maintenance block windows.
"""
import os
import time
from typing import Dict, List, Any, Optional
import numpy as np

from app.ml.st_gnn.graph_topology import STATION_NODES, NODE_INDEX_MAP, NUM_NODES
from app.ml.st_gnn.model import STGNNConflictRiskModel

WEIGHTS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "weights", "st_gnn_weights.npz")

_MODEL_INSTANCE: Optional[STGNNConflictRiskModel] = None


def get_st_gnn_model() -> STGNNConflictRiskModel:
    """Singleton getter that loads trained weights."""
    global _MODEL_INSTANCE
    if _MODEL_INSTANCE is None:
        model = STGNNConflictRiskModel()
        if os.path.exists(WEIGHTS_PATH):
            model.load_weights(WEIGHTS_PATH)
        _MODEL_INSTANCE = model
    return _MODEL_INSTANCE


def predict_st_gnn_conflict_risk(
    corridor: str = "NDLS-GZB",
    preferred_window: str = "01:30 - 04:00",
    duration_hours: float = 2.5,
    department: str = "Engineering",
    requires_power_block: bool = False,
    requires_traffic_block: bool = True,
    weather_condition: str = "Clear",
    overdue_days: int = 0
) -> Dict[str, Any]:
    """
    Executes ST-GNN neural inference on a proposed maintenance block demand.
    """
    t_start = time.perf_counter()
    model = get_st_gnn_model()

    # 1. Synthesize current corridor state sequence X (N=12, T=8, F=6)
    time_steps = 8
    num_features = 6
    X_seq = np.zeros((NUM_NODES, time_steps, num_features), dtype=np.float32)

    # Determine if window is night slot
    is_night = any(w in preferred_window.lower() for w in ("01:", "02:", "03:", "23:"))
    weather_factor = 1.0 if weather_condition == "Clear" else (1.4 if weather_condition == "Monsoon" else 1.8)

    # Primary nodes associated with corridor
    corridor_nodes_map = {
        "NDLS-GZB": [0, 1, 5, 6, 7, 8],      # NDLS, TKJ, ANVT, SBB, CNJ, GZB
        "GZB-MB":   [8, 9, 10, 11],          # GZB, PKW, HPU, MB
        "NDLS-AGC": [0, 1, 2, 3, 4],          # NDLS, TKJ, NZM, OKA, FDB
        "DLI-RE":   [0, 1, 5, 6],
    }
    target_nodes = corridor_nodes_map.get(corridor, [0, 6, 8])

    for n_idx in range(NUM_NODES):
        is_corridor_member = n_idx in target_nodes
        base_train_density = (0.25 if is_night else 0.75) * (1.2 if is_corridor_member else 0.7)

        for t in range(time_steps):
            X_seq[n_idx, t, 0] = base_train_density
            X_seq[n_idx, t, 1] = min(1.0, base_train_density * (1.1 + 0.1 * (duration_hours / 3.0)))
            X_seq[n_idx, t, 2] = 1.0 if (is_corridor_member and t >= 4) else 0.0
            X_seq[n_idx, t, 3] = 0.6 if (is_corridor_member and t >= 4) else 0.0
            X_seq[n_idx, t, 4] = 1.0 if (requires_power_block and is_corridor_member and t >= 4) else 0.0
            X_seq[n_idx, t, 5] = weather_factor / 2.0

    # 2. Forward inference through ST-GNN
    conflict_prob, predicted_delay, node_risks, _ = model.forward_sample(X_seq)
    inference_ms = round((time.perf_counter() - t_start) * 1000, 2)

    risk_pct = round(float(conflict_prob) * 100, 1)

    if risk_pct >= 65.0:
        level = "CRITICAL"
        rec = "Spatio-temporal bottleneck detected. Bundling with shadow corridor or deferring to golden night slot strongly advised."
    elif risk_pct >= 40.0:
        level = "HIGH"
        rec = "Traffic contention likely. Recommend 20-min safety buffer and advance Form T/409 Caution Order."
    elif risk_pct >= 20.0:
        level = "MEDIUM"
        rec = "Manageable corridor occupancy. Section controller monitoring recommended."
    else:
        level = "LOW"
        rec = "Optimal slot with minimal timetable impedance. Immediate sanction feasible."

    # Build station risk mapping
    heatmap = {}
    bottlenecks = []
    for idx, station in enumerate(STATION_NODES):
        s_risk = round(float(node_risks[idx]) * 100, 1)
        heatmap[station["id"]] = s_risk
        if s_risk >= 50.0:
            bottlenecks.append({
                "stationId": station["id"],
                "stationName": station["name"],
                "riskPercent": s_risk,
                "lines": station["lines"]
            })

    return {
        "model": "ST-GNN (Spatio-Temporal Graph Neural Network)",
        "framework": "PyTorch Geometric Topology Convolutions + Temporal GRU",
        "conflictRiskPercent": risk_pct,
        "riskLevel": level,
        "cascadeDelayMinutes": round(float(predicted_delay), 1),
        "aiRecommendation": rec,
        "bottleneckStations": bottlenecks,
        "stationRiskHeatmap": heatmap,
        "inferenceLatencyMs": inference_ms,
        "safetyBufferRecommendationMinutes": 30 if risk_pct >= 65 else (15 if risk_pct >= 35 else 5)
    }
