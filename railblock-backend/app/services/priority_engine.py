"""
Deterministic Explainable Priority Engine for RAILBLOCK (v3.0)
Calculates priority strictly from factual railway operational inputs:
- Maintenance category and subtype
- Defect severity & asset condition
- Passenger / traffic impact
- Corridor traffic density
- Overdue duration & emergency indicators
Zero random scores, zero black-box numbers. Fully audit-explainable.
"""
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone
from app.domain.railway_registry import STRUCTURED_MAINTENANCE_TAXONOMY, lookup_subtype_defaults

SEVERITY_SCORES = {
    "CRITICAL": 30,
    "HIGH": 20,
    "MEDIUM": 10,
    "LOW": 5
}

TRAFFIC_IMPACT_SCORES = {
    "LINE_CLOSED": 20,
    "SEVERE": 20,
    "REGULATED": 10,
    "DIVERTED": 10,
    "ZERO_DELAY": 0
}

ASSET_CONDITION_SCORES = {
    "IMMINENT_FAILURE": 15,
    "DEGRADED": 8,
    "PREVENTIVE": 2
}

CORRIDOR_DENSITY_BONUS = {
    "NDLS-GZB": 5,
    "DDU-PRYJ": 5,
    "MGS-DDU": 5,
    "HWH-BWN": 5,
    "CSMT-KYN": 5,
    "BCT-ST": 4,
    "BCT-VR": 4,
    "HWH-KGP": 4
}


def calculate_system_priority(
    maintenance_type: str = "TRACK",
    subtype: Optional[str] = None,
    defect_severity: str = "Medium",
    traffic_impact_status: Optional[str] = "Zero Delay",
    asset_condition: Optional[str] = "PREVENTIVE",
    overdue_days: int = 0,
    is_emergency: bool = False,
    corridor: Optional[str] = "NDLS-GZB",
    **kwargs
) -> Dict[str, Any]:
    """
    Computes deterministic priority score (0-100) and human-readable explanation reasons.
    """
    # Keyword aliases for flexibility across models and routers
    if "maintenance_subtype" in kwargs and not subtype:
        subtype = kwargs["maintenance_subtype"]
    if "severity" in kwargs and defect_severity == "Medium":
        defect_severity = kwargs["severity"]
    if "traffic_impact" in kwargs and traffic_impact_status == "Zero Delay":
        traffic_impact_status = kwargs["traffic_impact"]

    reasons: List[str] = []
    score = 0

    # 1. Base Maintenance Type Criticality
    m_type_upper = (maintenance_type or "TRACK").upper()
    cat_data = STRUCTURED_MAINTENANCE_TAXONOMY.get(m_type_upper)
    subtype_defaults = lookup_subtype_defaults(m_type_upper, (subtype or "").upper()) if subtype else None

    # If subtype wasn't found in current category (e.g. default TRACK used for OHE subtype), search all categories
    if subtype and not subtype_defaults:
        for cat_k, cat_v in STRUCTURED_MAINTENANCE_TAXONOMY.items():
            if (subtype or "").upper() in cat_v.get("subtypes", {}):
                subtype_defaults = cat_v["subtypes"][(subtype or "").upper()]
                cat_data = cat_v
                break

    if subtype_defaults:
        base_pts = subtype_defaults.get("baseCriticality", 25)
        score += base_pts
        reasons.append(f"Base maintenance criticality: {subtype_defaults['name']} ({base_pts} pts, {subtype_defaults.get('safetyRule', 'G&SR')})")
    elif cat_data:
        base_pts = 25
        score += base_pts
        reasons.append(f"Departmental category weight: {cat_data['label']} ({base_pts} pts)")
    else:
        base_pts = 20
        score += base_pts
        reasons.append(f"Standard maintenance classification ({base_pts} pts)")

    # 2. Defect Severity Weight
    sev_clean = str(defect_severity or "Medium").upper()
    sev_pts = SEVERITY_SCORES.get(sev_clean, 10)
    score += sev_pts
    reasons.append(f"Defect severity assessment: {sev_clean} (+{sev_pts} pts)")

    # 3. Traffic & Passenger Impact
    impact_clean = str(traffic_impact_status or "").upper()
    if any(k in impact_clean for k in ["CLOSED", "SEVERE", "CANCELLED", "HIGH"]):
        impact_pts = TRAFFIC_IMPACT_SCORES["SEVERE"]
        reasons.append(f"High passenger & freight traffic disruption risk (+{impact_pts} pts)")
    elif any(k in impact_clean for k in ["REGULATED", "DIVERTED", "RESTRICTION", "SPEED", "CAUTION"]):
        impact_pts = TRAFFIC_IMPACT_SCORES["REGULATED"]
        reasons.append(f"Traffic regulation / diversion required (+{impact_pts} pts)")
    else:
        impact_pts = 0
        reasons.append("Off-peak / zero passenger delay execution (+0 pts)")
    score += impact_pts

    # 4. Asset Condition / Track Geometry
    cond_clean = str(asset_condition or "").upper()
    if "IMMINENT" in cond_clean or "FAILURE" in cond_clean or "CRITICAL" in cond_clean:
        cond_pts = ASSET_CONDITION_SCORES["IMMINENT_FAILURE"]
        reasons.append(f"Asset condition: Imminent equipment / rail failure risk (+{cond_pts} pts)")
    elif any(k in cond_clean for k in ["DEGRADED", "CAUTION", "POOR", "DETERIORATED", "DEFICIENT"]):
        cond_pts = ASSET_CONDITION_SCORES["DEGRADED"]
        reasons.append(f"Asset parameter degraded below safety tolerances (+{cond_pts} pts)")
    else:
        cond_pts = ASSET_CONDITION_SCORES["PREVENTIVE"]
        reasons.append("Preventive routine maintenance cycle (+2 pts)")
    score += cond_pts

    # 5. Overdue Delay Accumulation (System-Designed Heuristic)
    od = max(0, int(overdue_days or 0))
    if od > 0:
        od_pts = min(od * 2, 20)
        score += od_pts
        reasons.append(f"Maintenance backlog [SYSTEM-DESIGNED HEURISTIC]: Task is {od} days overdue (+{od_pts} pts)")

    # 6. Corridor Density Bonus (System-Designed Heuristic)
    c_clean = str(corridor or "NDLS-GZB").upper()
    c_bonus = CORRIDOR_DENSITY_BONUS.get(c_clean, 0)
    if c_bonus > 0:
        score += c_bonus
        reasons.append(f"High Density Network (HDN) Corridor [SYSTEM-DESIGNED HEURISTIC]: {c_clean} (+{c_bonus} pts)")

    od_pts = min(od * 2, 20) if od > 0 else 0

    # 7. Emergency Defect Flag Override
    pre_emergency_score = score
    emergency_pts = 0
    if is_emergency:
        if score < 95:
            emergency_pts = 95 - score
            score = 95
        reasons.insert(0, "EMERGENCY DEFECT: Critical safety hazard flagged (auto-escalated to minimum 95 pts)")

    # Final normalization
    final_score = max(10, min(100, int(round(score))))

    if final_score >= 85:
        priority_level = "CRITICAL"
        priority_band = "P1_CRITICAL"
    elif final_score >= 70:
        priority_level = "HIGH"
        priority_band = "P2_HIGH"
    elif final_score >= 45:
        priority_level = "MEDIUM"
        priority_band = "P3_MEDIUM"
    else:
        priority_level = "LOW"
        priority_band = "P4_LOW"

    breakdown = {
        "maintenanceCriticality": base_pts,
        "defectSeverity": sev_pts,
        "trafficImpact": impact_pts,
        "assetCondition": cond_pts,
        "overdue": od_pts,
        "corridorDensity": c_bonus,
        "emergency": emergency_pts,
        "total": final_score,
        # Standardized snake_case aliases for tests & reporting
        "subtype_base": base_pts,
        "defect_severity": sev_pts,
        "traffic_impact": impact_pts,
        "asset_condition": cond_pts,
        "overdue_backlog": od_pts,
        "hdn_density": c_bonus
    }

    if is_emergency:
        rationale = (
            "EMERGENCY SAFETY OVERRIDE: Priority score elevated to minimum safety threshold (95+). "
            f"Operational base factors: Subtype ({base_pts} pts), Severity ({sev_pts} pts), "
            f"Traffic Impact ({impact_pts} pts), Asset Condition ({cond_pts} pts), Overdue Backlog ({od_pts} pts)."
        )
    else:
        rationale = (
            f"Authoritative priority calculated automatically: Subtype base criticality ({base_pts} pts), "
            f"Defect safety severity ({sev_pts} pts), Traffic impact status ({impact_pts} pts), "
            f"Asset condition ({cond_pts} pts), Overdue backlog ({od_pts} pts), HDN corridor bonus ({c_bonus} pts)."
        )

    return {
        "priority": priority_level,
        "priorityLevel": priority_level,
        "priorityBand": priority_band,
        "priorityScore": final_score,
        "breakdown": breakdown,
        "rationale": rationale,
        "reasons": reasons,
        "isDeterministic": True,
        "calculatedAt": datetime.now(timezone.utc).isoformat(),
        "engineVersion": "3.0"
    }

