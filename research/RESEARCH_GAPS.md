# Research Gaps and Future Investigations

**Project:** RAILBLOCK (SIH Problem Statement 26027)  
**Document Classification:** Academic Future Work & Methodological Roadmap  

---

## 1. Unresolved Research Gaps in the Current Prototype

### Gap 1: Validation Against Proprietary Field Telemetry
- **Current State:** The system is evaluated on synthetic datasets generated from RDSO parameter distributions.
- **Future Work:** Establish a formalized data sharing protocol with CRIS (Centre for Railway Information Systems) to benchmark the trained GBDT and Quantile regression models against historical Control Office Application (COA) and Freight Operations Information System (FOIS) logs.
- **Evaluation Target:** Measure domain shift degradation and generalization error on live corridor feeds.

### Gap 2: Rigorous Graph Neural Network Integration
- **Current State:** A prototype Spatio-Temporal Graph Neural Network (ST-GNN) is implemented in NumPy for station node risk evaluation, but is not coupled into the primary scheduling optimization critical path.
- **Future Work:** Implement a PyTorch Geometric (PyG) GNN architecture using Spatio-Temporal Graph Convolutional Networks (ST-GCN) or Diffusion Convolutional Recurrent Neural Networks (DCRNN) trained on multi-station corridor delay propagation matrices.
- **Evaluation Target:** Quantify whether graph convolutions improve delay prediction over tabular gradient boosting.

### Gap 3: Fine-Tuning a Large Language Model for Railway Rulebooks
- **Current State:** The rulebook reasoning engine uses deterministic templates matching G&SR 1976 and ACTM rules.
- **Future Work:** Fine-tune an open-weights causal LLM (e.g., Llama 3 8B or Mistral 7B) using Parameter-Efficient Fine-Tuning (QLoRA) on a curated corpus of Indian Railways General & Subsidiary Rules, Permanent Way Manual, and Block Working Manual.
- **Evaluation Target:** Benchmark statutory citation accuracy, hallucination rates, and legal compliance on holdout corridor scenarios.

### Gap 4: Microscopic Yard & Turnout Level Constraints
- **Current State:** The current conflict detector evaluates mesoscopic section tracks (`UP Main`, `DN Main`).
- **Future Work:** Incorporate microscopic yard interlocking topologies (point machine positions, crossover turnouts, and signal clearance points) using RailML or OpenTrack schema standards.

### Gap 5: Multi-Objective Pareto Optimization
- **Current State:** The CP-SAT solver uses a weighted sum objective function combining priority gain and overrun risk penalties.
- **Future Work:** Implement explicit multi-objective Pareto frontier exploration (NSGA-II or multi-objective CP-SAT) to present controllers with non-dominated trade-offs between track possession hours and train punctuality impact.
