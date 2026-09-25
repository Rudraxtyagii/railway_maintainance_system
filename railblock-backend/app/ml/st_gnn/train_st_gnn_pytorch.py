"""
PyTorch Geometric (PyG) Implementation of ST-GNN for SIH PS 26027
Demonstrates the PyTorch ST-GNN architecture utilizing torch_geometric.nn.GCNConv
and torch.nn.GRU for multi-task railway conflict risk prediction and delay forecasting.
"""
import os
import json
from typing import Optional

# Architecture definition formatted for PyG environments
PYTORCH_ST_GNN_CODE = '''
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GCNConv

class PyTorchSTGNN(nn.Module):
    """
    Spatio-Temporal Graph Neural Network in PyTorch Geometric (PyG).
    - Spatial Convolutions: 2-layer GCNConv over Railway Track Adjacency
    - Temporal Aggregation: Bidirectional GRU across schedule rolling windows
    - Readout Head: Multi-Task Classifier (Conflict Risk) & Regressor (Cascade Delay)
    """
    def __init__(self, in_channels: int = 6, spatial_dim: int = 32, hidden_dim: int = 64):
        super().__init__()
        self.conv1 = GCNConv(in_channels, spatial_dim)
        self.conv2 = GCNConv(spatial_dim, spatial_dim)
        self.gru = nn.GRU(input_size=spatial_dim, hidden_size=hidden_dim, batch_first=True)
        
        # Conflict Risk Probability Head (0 to 1)
        self.fc_conflict = nn.Sequential(
            nn.Linear(hidden_dim, 32),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(32, 1),
            nn.Sigmoid()
        )
        
        # Cascade Delay Head (in minutes)
        self.fc_delay = nn.Sequential(
            nn.Linear(hidden_dim, 32),
            nn.ReLU(),
            nn.Linear(32, 1),
            nn.ReLU()
        )

    def forward(self, x_seq, edge_index, edge_weight=None):
        # x_seq: [Batch, Time_Steps, Num_Nodes, In_Channels]
        batch_size, time_steps, num_nodes, in_channels = x_seq.shape
        spatial_embeddings = []
        
        for t in range(time_steps):
            x_t = x_seq[:, t, :, :].reshape(-1, in_channels)
            h = F.relu(self.conv1(x_t, edge_index, edge_weight))
            h = F.relu(self.conv2(h, edge_index, edge_weight))
            h = h.view(batch_size, num_nodes, -1).mean(dim=1) # Graph Readout
            spatial_embeddings.append(h)
            
        seq_tensor = torch.stack(spatial_embeddings, dim=1) # [Batch, Time_Steps, Spatial_Dim]
        _, h_n = self.gru(seq_tensor) # Final temporal hidden state [1, Batch, Hidden_Dim]
        h_final = h_n.squeeze(0)
        
        conflict_risk = self.fc_conflict(h_final)
        cascade_delay = self.fc_delay(h_final)
        return conflict_risk, cascade_delay
'''

def get_pytorch_spec() -> dict:
    return {
        "framework": "PyTorch 2.2+ / PyTorch Geometric (PyG)",
        "layers": {
            "spatial": "GCNConv(6 -> 32) -> ReLU -> GCNConv(32 -> 32)",
            "temporal": "GRU(32 -> 64, num_layers=1, batch_first=True)",
            "readout": "Global Mean Pooling over Stations",
            "heads": {
                "conflict_classifier": "Linear(64->32) -> ReLU -> Dropout(0.2) -> Linear(32->1) -> Sigmoid",
                "delay_regressor": "Linear(64->32) -> ReLU -> Linear(32->1) -> ReLU"
            }
        },
        "loss_functions": "BCEWithLogitsLoss (Conflict) + HuberLoss (Delay)",
        "optimizer": "AdamW(lr=1e-3, weight_decay=1e-4)"
    }
