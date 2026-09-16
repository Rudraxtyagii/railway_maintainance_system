"""
Deterministic Priority Scoring Router for RAILBLOCK (v3.0)
Calculates and ranks maintenance requests based strictly on factual railway parameters:
maintenance category, defect severity, traffic impact, asset condition, and overdue status.
"""
from typing import List, Optional
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import get_current_user, require_roles
from app.database import get_db
from app.db_models import TaskDB
from app.data import TASKS
from app.services.priority_engine import calculate_system_priority


router = APIRouter(prefix="/api/priority", tags=["Priority Scoring"], dependencies=[Depends(get_current_user)])


class PriorityCalculateRequest(BaseModel):
    maintenanceType: str = Field("TRACK", description="TRACK, SIGNALLING, TRACTION_OHE, CIVIL_BRIDGES, OPERATING")
    subtype: Optional[str] = Field(None, description="Subtype key, e.g. BCM_DEEP_SCREENING, POINT_MACHINE")
    severity: str = Field("Medium", description="Critical, High, Medium, Low")
    trafficImpactStatus: Optional[str] = Field("Zero Delay", description="Line Closed, Regulated, Zero Delay")
    assetCondition: Optional[str] = Field("PREVENTIVE", description="IMMINENT_FAILURE, DEGRADED, PREVENTIVE")
    overdueDays: Optional[int] = Field(0, description="Number of days task is overdue")
    isEmergency: Optional[bool] = Field(False, description="Emergency defect indicator")
    corridor: Optional[str] = Field("NDLS-GZB", description="HDN Corridor code")


class PriorityCalculateResponse(BaseModel):
    priority: str
    priorityLevel: str
    priorityBand: str
    priorityScore: int
    breakdown: dict
    rationale: str
    reasons: List[str]
    isDeterministic: bool = True
    calculatedAt: Optional[str] = None
    engineVersion: str = "3.0"


@router.post("/calculate", response_model=PriorityCalculateResponse)
def calculate_priority_endpoint(
    body: PriorityCalculateRequest,
    current_user: dict = Depends(require_roles(["PLANNER_ADMIN"]))
):
    """
    Deterministic priority calculation for administrative governance inspection.
    Restricted strictly to PLANNER_ADMIN users.
    """
    res = calculate_system_priority(
        maintenance_type=body.maintenanceType,
        subtype=body.subtype,
        defect_severity=body.severity,
        traffic_impact_status=body.trafficImpactStatus,
        asset_condition=body.assetCondition,
        overdue_days=body.overdueDays or 0,
        is_emergency=bool(body.isEmergency),
        corridor=body.corridor
    )
    return PriorityCalculateResponse(**res)


@router.get("/ranking", response_model=List[dict])
def priority_ranking(
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles(["PLANNER_ADMIN"]))
):
    """
    Returns every departmental task ranked by priorityScore, highest first.
    Restricted strictly to PLANNER_ADMIN users.
    """
    tasks = db.query(TaskDB).order_by(TaskDB.priority_score.desc()).all()
    if tasks:
        return [t.to_dict(user_role="PLANNER_ADMIN") for t in tasks]
    return sorted(TASKS, key=lambda t: t.get("priorityScore", 50), reverse=True)

