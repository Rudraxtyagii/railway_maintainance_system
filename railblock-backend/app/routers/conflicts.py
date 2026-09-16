"""
Deterministic Conflicts and Bundles Router for RAILBLOCK (v3.0)
Provides conflict listing, live pre-submission conflict checking, and resolution workflows.
"""
from typing import List, Optional
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import get_current_user, require_roles
from app.database import get_db
from app.db_models import ConflictDB, BundleDB, TaskDB
from app.errors import ProblemException
from app.models import Bundle, Conflict, ConflictResolveRequest
from app.realtime import broadcast_event
from app.services.conflict_detector import evaluate_two_tasks_conflict, find_all_task_conflicts

conflicts_router = APIRouter(prefix="/api/conflicts", tags=["Conflicts"], dependencies=[Depends(get_current_user)])
bundles_router = APIRouter(prefix="/api/bundles", tags=["Bundles"], dependencies=[Depends(get_current_user)])


class ConflictCheckRequest(BaseModel):
    corridor: str
    requestedDate: str
    plannedStartTime: str = "01:30"
    plannedEndTime: str = "04:30"
    lineType: Optional[str] = "UP Main"
    sectionName: Optional[str] = None
    location: Optional[str] = None
    department: Optional[str] = "Engineering"
    requiresPowerBlock: Optional[bool] = False
    requiresTrafficBlock: Optional[bool] = True
    excludeTaskId: Optional[str] = None


@conflicts_router.get("", response_model=List[dict])
def list_conflicts(db: Session = Depends(get_db)):
    """Lists all open and resolved maintenance conflicts."""
    conflicts = db.query(ConflictDB).order_by(ConflictDB.status.asc()).all()
    return [c.to_dict() for c in conflicts]


@conflicts_router.post("/check", response_model=List[dict])
def check_conflicts_for_candidate(body: ConflictCheckRequest, db: Session = Depends(get_db)):
    """
    Live pre-submission conflict check:
    Tests candidate requisition parameters against all active registered blocks.
    Returns list of any clashing blocks before saving.
    """
    candidate_dict = body.dict()
    candidate_dict["id"] = body.excludeTaskId or "CANDIDATE"

    db_tasks = db.query(TaskDB).filter(
        TaskDB.status.notin_(["Cancelled", "Rejected"])
    ).all()
    tasks_list = [t.to_dict() for t in db_tasks]

    detected = []
    for other in tasks_list:
        if other["id"] == candidate_dict["id"]:
            continue
        c = evaluate_two_tasks_conflict(candidate_dict, other)
        if c:
            detected.append(c)

    return detected


@conflicts_router.post("/{conflict_id}/resolve", response_model=dict)
def resolve_conflict(
    conflict_id: str,
    body: ConflictResolveRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles("PLANNER_ADMIN", "FIELD_CONTROLLER", "ADMIN"))
):
    import uuid
    import hashlib
    from datetime import datetime
    from app.db_models import AuditLogDB, NotificationDB

    conflict = db.query(ConflictDB).filter(ConflictDB.id == conflict_id).first()
    if conflict is None:
        raise ProblemException(404, "Not Found", f"Conflict '{conflict_id}' does not exist in database.")

    u_name = current_user.get("name") or current_user.get("username", "Section Controller")
    u_id = current_user.get("id", "USR-01")
    u_role = current_user.get("role", "FIELD_CONTROLLER")

    req_status = (body.status or "RESOLVED_BY_CONTROLLER").strip().upper()
    if "WAIVE" in req_status:
        target_status = "WAIVED_BY_AUTHORIZED_CONTROLLER"
    elif "CANCEL" in req_status:
        target_status = "CANCELLED"
    else:
        target_status = "RESOLVED_BY_CONTROLLER"

    raw_sig = f"{u_id}:{conflict_id}:{target_status}:{datetime.utcnow().isoformat()}"
    sig = f"IR-CRIS-SIG-{u_id}-{hashlib.sha256(raw_sig.encode()).hexdigest()[:16].upper()}"

    conflict.status = target_status
    conflict.resolution = body.resolution
    conflict.resolution_method = f"Controller Sanction by {u_name} ({u_role}) [Sig: {sig[:14]}...]"

    # Check associated tasks to update has_conflicts
    task_ids = conflict.task_ids or []
    for tid in task_ids:
        other_open = db.query(ConflictDB).filter(
            ConflictDB.id != conflict_id,
            ConflictDB.status.in_(["Open", "OPEN"])
        ).all()
        has_other = any(tid in (c.task_ids or []) for c in other_open)
        task_rec = db.query(TaskDB).filter(TaskDB.id == tid).first()
        if task_rec:
            task_rec.has_conflicts = has_other
            c_ids = list(task_rec.conflict_ids or [])
            if not has_other and conflict_id in c_ids:
                task_rec.conflict_ids = [c for c in c_ids if c != conflict_id]

    # Record in Audit Log
    audit = AuditLogDB(
        user_id=u_id,
        action=f"CONFLICT_{target_status}",
        resource_type="Conflict",
        resource_id=conflict.id,
        details=f"{u_name} ({u_role}) transitioned conflict {conflict.id} on {conflict.corridor} to {target_status}. Reason: {body.resolution}. Sig: {sig}",
        timestamp=datetime.utcnow()
    )
    db.add(audit)

    # Targeted Notification
    notif_id = f"NOTIF-{uuid.uuid4().hex[:8].upper()}"
    notif = NotificationDB(
        id=notif_id,
        type="success" if target_status != "CANCELLED" else "warning",
        title=f"Conflict {target_status.replace('_', ' ').title()}: {conflict.id}",
        message=f"Conflict on corridor {conflict.corridor} between tasks {', '.join(task_ids)} has been {target_status.replace('_', ' ').lower()} by {u_name}. Reason: {body.resolution}.",
        timestamp="Just now",
        read=False,
        category="Conflict",
        related_id=conflict.id,
        created_at=datetime.utcnow()
    )
    db.add(notif)

    db.commit()
    db.refresh(conflict)

    broadcast_event("NOTIFICATION_CREATED", notif.to_dict())
    broadcast_event("CONFLICT_RESOLVED", conflict.to_dict())
    broadcast_event("METRICS_UPDATED", {"reason": "CONFLICT_RESOLVED"})

    return conflict.to_dict()


@bundles_router.get("", response_model=List[dict])
def list_bundles(db: Session = Depends(get_db)):
    bundles = db.query(BundleDB).all()
    return [b.to_dict() for b in bundles]


def _transition_bundle(bundle_id: str, new_status: str, db: Session) -> dict:
    bundle = db.query(BundleDB).filter(BundleDB.id == bundle_id).first()
    if bundle is None:
        raise ProblemException(404, "Not Found", f"Bundle '{bundle_id}' does not exist in database.")

    if bundle.status not in ("Candidate", "Accepted", "Rejected"):
        raise ProblemException(409, "Conflict", f"Bundle '{bundle_id}' is in an unrecognized state.")

    bundle.status = new_status
    db.commit()
    db.refresh(bundle)

    broadcast_event("BUNDLE_STATUS_CHANGED", bundle.to_dict())
    broadcast_event("METRICS_UPDATED", {"reason": "BUNDLE_STATUS_CHANGED"})

    return bundle.to_dict()


@bundles_router.post("/{bundle_id}/accept", response_model=dict)
def accept_bundle(bundle_id: str, db: Session = Depends(get_db)):
    return _transition_bundle(bundle_id, "Accepted", db)


@bundles_router.post("/{bundle_id}/reject", response_model=dict)
def reject_bundle(bundle_id: str, db: Session = Depends(get_db)):
    return _transition_bundle(bundle_id, "Rejected", db)
