"""
Dual-Model Hybrid Service Coordinator
Binds the two core neural models:
  1. ST-GNN (Spatio-Temporal Graph Neural Network) for conflict prediction
  2. Fine-Tuned LLaMA-3-8B (LoRA on G&SR / IRPWM / ACTM) for statutory explanations
Produces a unified, high-integrity decision intelligence package for Section Controllers and Engineers.
"""
from typing import Dict, Any, Optional

from app.ml.st_gnn.inference import predict_st_gnn_conflict_risk
from app.ml.st_gnn.graph_topology import STATION_NODES, TRACK_EDGES
from app.ml.llama3_rulebook.rulebook_engine import get_llama3_engine
from app.ml.llama3_rulebook.caution_orders import generate_form_t409, generate_form_t351


def evaluate_dual_model_hybrid(
    corridor: str = "NDLS-GZB",
    department: str = "Engineering",
    defect_type: str = "Track Geometry / Ballast Deficiency",
    location: str = "Km 22/4 - 24/0 UP Main",
    preferred_window: str = "01:30 - 04:00",
    duration_hours: float = 2.5,
    requires_power_block: bool = False,
    requires_traffic_block: bool = True,
    weather_condition: str = "Clear",
    overdue_days: int = 7,
    speed_restriction_kmph: int = 30
) -> Dict[str, Any]:
    """
    Executes the complete Dual-Model Hybrid pipeline:
    Step 1: ST-GNN analyzes physical network topology and predicts conflict risk + delay.
    Step 2: Fine-Tuned LLaMA-3-8B interprets ST-GNN telemetry, evaluates G&SR / ACTM / IRPWM,
            and generates chain-of-thought explanation + Form T/409 Caution Order.
    """
    # 1. Execute ST-GNN Graph Neural Network
    st_gnn_result = predict_st_gnn_conflict_risk(
        corridor=corridor,
        preferred_window=preferred_window,
        duration_hours=duration_hours,
        department=department,
        requires_power_block=requires_power_block,
        requires_traffic_block=requires_traffic_block,
        weather_condition=weather_condition,
        overdue_days=overdue_days
    )

    conflict_risk_pct = st_gnn_result["conflictRiskPercent"]

    # 2. Execute Fine-Tuned LLaMA-3-8B Engine
    llama3_engine = get_llama3_engine()
    llama3_explanation = llama3_engine.explain_block_decision(
        corridor=corridor,
        department=department,
        defect_type=defect_type,
        location=location,
        duration_hours=duration_hours,
        preferred_window=preferred_window,
        st_gnn_risk_percent=conflict_risk_pct,
        requires_power_block=requires_power_block,
        requires_traffic_block=requires_traffic_block,
        speed_restriction_kmph=speed_restriction_kmph
    )

    # 3. Generate Draft Statutory Dispatch Forms
    caution_order = generate_form_t409(
        corridor=corridor,
        location=location,
        speed_restriction_kmph=speed_restriction_kmph,
        reason=defect_type,
        valid_from=preferred_window.split(" - ")[0] if " - " in preferred_window else "01:30",
        valid_to=preferred_window.split(" - ")[1] if " - " in preferred_window else "04:00"
    )

    disconnection_memo = None
    if "snt" in department.lower() or "signal" in department.lower():
        disconnection_memo = generate_form_t351(
            station="Sahibabad Junction (SBB)",
            gear_id=f"Interlocking Gear / {defect_type}"
        )

    # 4. Compose Unified Dual-Model Hybrid Report
    return {
        "status": "EVALUATED_SUCCESSFULLY",
        "pipeline": "Dual-Model Hybrid Architecture",
        "stGnnModel": {
            "name": st_gnn_result["model"],
            "framework": st_gnn_result["framework"],
            "conflictRiskPercent": conflict_risk_pct,
            "riskLevel": st_gnn_result["riskLevel"],
            "cascadeDelayMinutes": st_gnn_result["cascadeDelayMinutes"],
            "safetyBufferMinutes": st_gnn_result["safetyBufferRecommendationMinutes"],
            "bottleneckStations": st_gnn_result["bottleneckStations"],
            "stationRiskHeatmap": st_gnn_result["stationRiskHeatmap"],
            "latencyMs": st_gnn_result["inferenceLatencyMs"]
        },
        "llama3Model": {
            "name": llama3_explanation["model"],
            "baseModel": llama3_explanation["baseModel"],
            "architecture": llama3_explanation["architecture"],
            "summary": llama3_explanation["summaryExplanation"],
            "reasoningChain": llama3_explanation["reasoningChain"],
            "statutoryCitations": llama3_explanation["statutoryCitations"],
            "latencyMs": llama3_explanation["inferenceLatencyMs"]
        },
        "dispatchArtifacts": {
            "cautionOrderFormT409": caution_order,
            "disconnectionNoticeFormT351": disconnection_memo,
            "ptwRequired": requires_power_block
        },
        "totalPipelineLatencyMs": round(st_gnn_result["inferenceLatencyMs"] + llama3_explanation["inferenceLatencyMs"], 2)
    }
