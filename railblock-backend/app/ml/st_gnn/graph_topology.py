"""
Railway Network Graph Topology Module for ST-GNN
Defines the Northern Railway Delhi-Ghaziabad-Moradabad / Delhi-Agra High Density Network (HDN).
Represents Stations, Yards, and Interlocking Cabins as Nodes V, and physical track corridors as Edges E.
Calculates Normalized Adjacency Matrix A_hat and Graph Laplacian for Spatial Graph Convolutions.
"""
import math
from typing import Dict, List, Tuple
import numpy as np

# 12 Core Nodes in Northern Railway Division
STATION_NODES = [
    {"id": "NDLS", "name": "New Delhi Main", "km": 0.0, "lines": 4, "type": "Terminal_Junction", "lat": 28.643, "lon": 77.219},
    {"id": "TKJ",  "name": "Tilak Bridge", "km": 2.6, "lines": 4, "type": "Suburban_Station", "lat": 28.625, "lon": 77.242},
    {"id": "NZM",  "name": "Hazrat Nizamuddin", "km": 7.1, "lines": 4, "type": "Major_Junction", "lat": 28.588, "lon": 77.253},
    {"id": "OKA",  "name": "Okhla Cabin", "km": 10.5, "lines": 3, "type": "Block_Cabin", "lat": 28.557, "lon": 77.269},
    {"id": "FDB",  "name": "Faridabad Yard", "km": 28.8, "lines": 3, "type": "Industrial_Yard", "lat": 28.408, "lon": 77.317},
    {"id": "ANVT", "name": "Anand Vihar Terminal", "km": 12.4, "lines": 4, "type": "Terminal_Junction", "lat": 28.650, "lon": 77.315},
    {"id": "SBB",  "name": "Sahibabad Junction", "km": 18.2, "lines": 4, "type": "Quadruple_Junction", "lat": 28.672, "lon": 77.348},
    {"id": "CNJ",  "name": "Chander Nagar Cabin", "km": 15.6, "lines": 2, "type": "Block_Cabin", "lat": 28.661, "lon": 77.330},
    {"id": "GZB",  "name": "Ghaziabad West / Central", "km": 24.8, "lines": 4, "type": "Critical_Junction", "lat": 28.669, "lon": 77.430},
    {"id": "PKW",  "name": "Pilkhuwa Section", "km": 49.2, "lines": 2, "type": "Intermediate_Station", "lat": 28.712, "lon": 77.652},
    {"id": "HPU",  "name": "Hapur Junction", "km": 61.5, "lines": 2, "type": "Junction", "lat": 28.729, "lon": 77.781},
    {"id": "MB",   "name": "Moradabad Division Yard", "km": 165.0, "lines": 3, "type": "Divisional_Terminal", "lat": 28.838, "lon": 78.776},
]

NODE_INDEX_MAP = {node["id"]: idx for idx, node in enumerate(STATION_NODES)}
NUM_NODES = len(STATION_NODES)

# Directed/Undirected Railway Track Edges: (Source, Target, Length_km, Num_Lines, Max_Speed_kmph, Electrified)
TRACK_EDGES: List[Tuple[str, str, float, int, int, bool]] = [
    ("NDLS", "TKJ", 2.6, 4, 110, True),
    ("TKJ", "NZM", 4.5, 4, 120, True),
    ("NZM", "OKA", 3.4, 3, 110, True),
    ("OKA", "FDB", 18.3, 3, 130, True),
    ("NDLS", "ANVT", 12.4, 4, 110, True),
    ("TKJ", "ANVT", 9.8, 4, 110, True),
    ("ANVT", "CNJ", 3.2, 2, 90, True),
    ("CNJ", "SBB", 2.6, 2, 90, True),
    ("ANVT", "SBB", 5.8, 4, 110, True),
    ("SBB", "GZB", 6.6, 4, 130, True),
    ("GZB", "PKW", 24.4, 2, 110, True),
    ("PKW", "HPU", 12.3, 2, 110, True),
    ("HPU", "MB", 103.5, 2, 120, True),
]


def build_adjacency_matrix() -> np.ndarray:
    """
    Constructs weighted adjacency matrix A where weights represent normalized track connectivity.
    """
    A = np.zeros((NUM_NODES, NUM_NODES), dtype=np.float32)
    for u, v, length, lines, speed, _ in TRACK_EDGES:
        idx_u = NODE_INDEX_MAP[u]
        idx_v = NODE_INDEX_MAP[v]
        # Weight inversely proportional to travel time (higher connectivity for faster/closer nodes)
        travel_time_hours = length / max(speed, 30)
        weight = float(lines) / (travel_time_hours + 0.1)

        A[idx_u, idx_v] = weight
        A[idx_v, idx_u] = weight  # Railway bi-directional double/quadruple tracks

    return A


def compute_normalized_laplacian(A: np.ndarray) -> np.ndarray:
    """
    Computes renormalized graph convolution operator:
    A_hat = D_tilde^(-1/2) * (A + I) * D_tilde^(-1/2)
    Used in Kipf & Welling GCN formulation.
    """
    A_tilde = A + np.eye(A.shape[0], dtype=np.float32)
    degree = np.sum(A_tilde, axis=1)
    degree_inv_sqrt = np.power(degree, -0.5, where=degree > 0)
    degree_inv_sqrt[degree <= 0] = 0.0
    D_inv_sqrt = np.diag(degree_inv_sqrt)

    A_hat = D_inv_sqrt @ A_tilde @ D_inv_sqrt
    return A_hat.astype(np.float32)


# Precompute singleton topology
ADJACENCY_MATRIX = build_adjacency_matrix()
NORMALIZED_GCN_MATRIX = compute_normalized_laplacian(ADJACENCY_MATRIX)
