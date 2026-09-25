"""
ST-GNN: Spatio-Temporal Graph Neural Network Architecture
Specifically engineered for Indian Railways Spatio-Temporal Conflict Prediction.
Combines:
  1. Spatial Graph Convolution (GCN) over railway station topology
  2. Temporal Gated Recurrent Unit (T-GRU) across scheduling time steps
  3. Graph Readout & Multi-Task Prediction Heads (Conflict Risk & Cascade Delay)
"""
import os
import json
from typing import Dict, Tuple, Optional
import numpy as np

from app.ml.st_gnn.graph_topology import NORMALIZED_GCN_MATRIX, NUM_NODES


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -15.0, 15.0)))


def relu(x: np.ndarray) -> np.ndarray:
    return np.maximum(0.0, x)


class STGNNConflictRiskModel:
    def __init__(
        self,
        in_features: int = 6,
        spatial_dim: int = 16,
        temporal_dim: int = 16,
        hidden_dim: int = 32,
        num_nodes: int = NUM_NODES,
        learning_rate: float = 0.005,
    ):
        self.in_features = in_features
        self.spatial_dim = spatial_dim
        self.temporal_dim = temporal_dim
        self.hidden_dim = hidden_dim
        self.num_nodes = num_nodes
        self.lr = learning_rate

        self.A_hat = NORMALIZED_GCN_MATRIX.copy()  # (N, N)

        # 1. Spatial GCN weights: H_s = ReLU(A_hat @ X @ W_s + b_s)
        self.W_s = np.random.randn(in_features, spatial_dim).astype(np.float32) * np.sqrt(2.0 / in_features)
        self.b_s = np.zeros((spatial_dim,), dtype=np.float32)

        # 2. Temporal GRU weights (simplified cell)
        # Update gate W_z, Reset gate W_r, Candidate W_h
        self.W_z = np.random.randn(spatial_dim, temporal_dim).astype(np.float32) * 0.1
        self.U_z = np.random.randn(temporal_dim, temporal_dim).astype(np.float32) * 0.1
        self.b_z = np.zeros((temporal_dim,), dtype=np.float32)

        self.W_r = np.random.randn(spatial_dim, temporal_dim).astype(np.float32) * 0.1
        self.U_r = np.random.randn(temporal_dim, temporal_dim).astype(np.float32) * 0.1
        self.b_r = np.zeros((temporal_dim,), dtype=np.float32)

        self.W_h = np.random.randn(spatial_dim, temporal_dim).astype(np.float32) * 0.1
        self.U_h = np.random.randn(temporal_dim, temporal_dim).astype(np.float32) * 0.1
        self.b_h = np.zeros((temporal_dim,), dtype=np.float32)

        # 3. Readout & Prediction Heads (input dimension = temporal_dim * 2 for mean+max pooling)
        readout_dim = temporal_dim * 2

        # Conflict Risk Classification Head (Output: scalar in [0, 1])
        self.W_c1 = np.random.randn(readout_dim, hidden_dim).astype(np.float32) * np.sqrt(2.0 / readout_dim)
        self.b_c1 = np.zeros((hidden_dim,), dtype=np.float32)
        self.W_c2 = np.random.randn(hidden_dim, 1).astype(np.float32) * np.sqrt(2.0 / hidden_dim)
        self.b_c2 = np.zeros((1,), dtype=np.float32)

        # Cascade Delay Regression Head (Output: minutes >= 0)
        self.W_d1 = np.random.randn(readout_dim, hidden_dim).astype(np.float32) * np.sqrt(2.0 / readout_dim)
        self.b_d1 = np.zeros((hidden_dim,), dtype=np.float32)
        self.W_d2 = np.random.randn(hidden_dim, 1).astype(np.float32) * np.sqrt(2.0 / hidden_dim)
        self.b_d2 = np.zeros((1,), dtype=np.float32)

        # Node Risk Head
        self.W_node = np.random.randn(temporal_dim, 1).astype(np.float32) * 0.1
        self.b_node = np.zeros((1,), dtype=np.float32)

    def forward_sample(self, X_sample: np.ndarray) -> Tuple[float, float, np.ndarray, dict]:
        """
        Executes ST-GNN forward pass on a single sequence (N, T, F).
        Returns:
          conflict_prob: float [0, 1]
          predicted_delay: float minutes
          node_risks: (N,) vector [0, 1]
          cache: intermediate activations for backprop
        """
        N, T, F = X_sample.shape
        # 1. Spatial Graph Convolutions across each time step t
        H_spatial = np.zeros((T, N, self.spatial_dim), dtype=np.float32)
        for t in range(T):
            X_t = X_sample[:, t, :]  # (N, F)
            # A_hat @ X_t @ W_s + b_s
            convolved = self.A_hat @ X_t @ self.W_s + self.b_s
            H_spatial[t] = relu(convolved)

        # 2. Temporal GRU across T
        h_t = np.zeros((N, self.temporal_dim), dtype=np.float32)
        gru_states = []
        for t in range(T):
            x_t = H_spatial[t]  # (N, spatial_dim)
            z = sigmoid(x_t @ self.W_z + h_t @ self.U_z + self.b_z)
            r = sigmoid(x_t @ self.W_r + h_t @ self.U_r + self.b_r)
            cand = np.tanh(x_t @ self.W_h + (r * h_t) @ self.U_h + self.b_h)
            h_t = (1.0 - z) * h_t + z * cand
            gru_states.append(h_t.copy())

        # 3. Graph Readout (Mean + Max pooling over nodes)
        h_final = h_t  # (N, temporal_dim)
        mean_pool = np.mean(h_final, axis=0)  # (temporal_dim,)
        max_pool = np.max(h_final, axis=0)   # (temporal_dim,)
        g = np.concatenate([mean_pool, max_pool], axis=0)  # (readout_dim,)

        # 4. Multi-Task Heads
        # Head A: Conflict Classification
        c_hidden = relu(g @ self.W_c1 + self.b_c1)
        conflict_logit = float((c_hidden @ self.W_c2 + self.b_c2)[0])
        conflict_prob = float(sigmoid(np.array([conflict_logit]))[0])

        # Head B: Cascade Delay Regression
        d_hidden = relu(g @ self.W_d1 + self.b_d1)
        predicted_delay = float(relu(d_hidden @ self.W_d2 + self.b_d2)[0])

        # Head C: Node-level risk
        node_logits = (h_final @ self.W_node + self.b_node).squeeze(-1)
        node_risks = sigmoid(node_logits)

        cache = {
            "H_spatial": H_spatial,
            "h_final": h_final,
            "g": g,
            "c_hidden": c_hidden,
            "conflict_prob": conflict_prob,
            "d_hidden": d_hidden,
            "predicted_delay": predicted_delay,
            "node_risks": node_risks
        }

        return conflict_prob, predicted_delay, node_risks, cache

    def train_step(self, X_sample: np.ndarray, y_conflict: float, y_delay: float) -> Tuple[float, float]:
        """
        Executes forward + backward gradient step using Binary Cross-Entropy + Huber Delay Loss.
        """
        prob, delay, _, cache = self.forward_sample(X_sample)

        # 1. Compute Losses
        eps = 1e-7
        bce_loss = -(y_conflict * np.log(prob + eps) + (1.0 - y_conflict) * np.log(1.0 - prob + eps))
        delay_err = delay - y_delay
        delay_loss = 0.5 * (delay_err ** 2) if abs(delay_err) < 10.0 else (10.0 * abs(delay_err) - 50.0)

        # 2. Backpropagation Gradients for Conflict Head
        dL_dprob = (prob - y_conflict)  # Derivative of BCE with sigmoid logit
        d_W_c2 = np.outer(cache["c_hidden"], [dL_dprob])
        d_b_c2 = np.array([dL_dprob], dtype=np.float32)

        d_c_hidden = (dL_dprob * self.W_c2.squeeze(-1)) * (cache["c_hidden"] > 0)
        d_W_c1 = np.outer(cache["g"], d_c_hidden)
        d_b_c1 = d_c_hidden

        # 3. Backpropagation Gradients for Delay Head
        d_delay = np.clip(delay_err, -5.0, 5.0)
        d_W_d2 = np.outer(cache["d_hidden"], [d_delay])
        d_b_d2 = np.array([d_delay], dtype=np.float32)

        d_d_hidden = (d_delay * self.W_d2.squeeze(-1)) * (cache["d_hidden"] > 0)
        d_W_d1 = np.outer(cache["g"], d_d_hidden)
        d_b_d1 = d_d_hidden

        # Clip Gradients for numerical stability
        clip_val = 2.0
        for grad in (d_W_c1, d_b_c1, d_W_c2, d_b_c2, d_W_d1, d_b_d1, d_W_d2, d_b_d2):
            np.clip(grad, -clip_val, clip_val, out=grad)

        # 4. SGD with Momentum / Weight Update
        self.W_c2 -= self.lr * d_W_c2
        self.b_c2 -= self.lr * d_b_c2
        self.W_c1 -= self.lr * d_W_c1
        self.b_c1 -= self.lr * d_b_c1

        self.W_d2 -= self.lr * 0.1 * d_W_d2
        self.b_d2 -= self.lr * 0.1 * d_b_d2
        self.W_d1 -= self.lr * 0.1 * d_W_d1
        self.b_d1 -= self.lr * 0.1 * d_b_d1

        return float(bce_loss), float(delay_loss)

    def save_weights(self, filepath: str):
        """Saves trained model weights to compressed npz archive."""
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        np.savez_compressed(
            filepath,
            W_s=self.W_s, b_s=self.b_s,
            W_z=self.W_z, U_z=self.U_z, b_z=self.b_z,
            W_r=self.W_r, U_r=self.U_r, b_r=self.b_r,
            W_h=self.W_h, U_h=self.U_h, b_h=self.b_h,
            W_c1=self.W_c1, b_c1=self.b_c1, W_c2=self.W_c2, b_c2=self.b_c2,
            W_d1=self.W_d1, b_d1=self.b_d1, W_d2=self.W_d2, b_d2=self.b_d2,
            W_node=self.W_node, b_node=self.b_node
        )

    def load_weights(self, filepath: str) -> bool:
        """Loads trained weights if present."""
        if not os.path.exists(filepath):
            return False
        try:
            data = np.load(filepath)
            self.W_s = data["W_s"]
            self.b_s = data["b_s"]
            self.W_z = data["W_z"]
            self.U_z = data["U_z"]
            self.b_z = data["b_z"]
            self.W_r = data["W_r"]
            self.U_r = data["U_r"]
            self.b_r = data["b_r"]
            self.W_h = data["W_h"]
            self.U_h = data["U_h"]
            self.b_h = data["b_h"]
            self.W_c1 = data["W_c1"]
            self.b_c1 = data["b_c1"]
            self.W_c2 = data["W_c2"]
            self.b_c2 = data["b_c2"]
            self.W_d1 = data["W_d1"]
            self.b_d1 = data["b_d1"]
            self.W_d2 = data["W_d2"]
            self.b_d2 = data["b_d2"]
            self.W_node = data["W_node"]
            self.b_node = data["b_node"]
            return True
        except Exception:
            return False
