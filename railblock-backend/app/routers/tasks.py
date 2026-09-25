"""
Departmental Requisition & Task Management Router for RAILBLOCK (v3.0)
Strictly enforces:
1. Departmental isolation for submission (PLANNER_ADMIN cannot create requests).
2. Deterministic system-calculated priority scoring (zero manual priority overrides).
3. Deterministic conflict detection upon creation with immediate ConflictDB persistence.
4. Strict HITL state machine initialization (status='Pending', hitl_status='PENDING_REVIEW').
"""
from typing import List, Optional
from datetime import datetime
import uuid
from fastapi import APIRouter, Depends, Query, status, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.auth import get_current_user
from app.database import get_db
from app.db_models import TaskDB, ConflictDB, AuditLogDB, NotificationDB
from app.models import Task, TaskCreate
from app.realtime import broadcast_event
from app.utils.date_time import parse_date_only, now_utc
from app.services.priority_engine import calculate_system_priority
from app.services.conflict_detector import evaluate_two_tasks_conflict

router = APIRouter(prefix="/api/tasks", tags=["Tasks"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=List[dict])
def list_tasks(
    department: Optional[str] = Query(None),
    corridor: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    status_: Optional[str] = Query(None, alias="status"),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Returns tasks directly from the PostgreSQL TaskDB table."""
    query = db.query(TaskDB)

    if department and department.upper() != "ALL":
        query = query.filter(TaskDB.department.ilike(f"%{department}%"))
    if corridor and corridor.upper() != "ALL":
        query = query.filter(TaskDB.corridor == corridor)
    if severity and severity.upper() != "ALL":
        query = query.filter(TaskDB.severity.ilike(f"%{severity}%"))
    if status_ and status_.upper() != "ALL":
        query = query.filter(TaskDB.status.ilike(f"%{status_}%"))
    if search:
        s = f"%{search.lower()}%"
        query = query.filter(
            or_(
                TaskDB.description.ilike(s),
                TaskDB.location.ilike(s),
                TaskDB.id.ilike(s),
                TaskDB.defect_type.ilike(s),
                TaskDB.section_name.ilike(s),
                TaskDB.block_purpose.ilike(s)
            )
        )

    user_role = current_user.get("role", "")
    tasks = query.order_by(TaskDB.priority_score.desc(), TaskDB.created_at.desc()).all()
    return [t.to_dict(user_role=user_role) for t in tasks]


@router.get("/{task_id}", response_model=dict)
def get_task(
    task_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    task = db.query(TaskDB).filter(TaskDB.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found in database.")
    user_role = current_user.get("role", "")
    return task.to_dict(user_role=user_role)


@router.post("", response_model=dict, status_code=status.HTTP_201_CREATED)
def create_task(body: TaskCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    user_role = current_user.get("role", "")
    if user_role == "PLANNER_ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin planners (Sr. DOM / Central Planners) review and approve block requisitions; maintenance requests must be submitted by Departmental Officers (Engineering, S&T, TRD)."
        )

    # 1. Deterministic System Priority Calculation
    prio_result = calculate_system_priority(
        maintenance_type=body.maintenanceType or "TRACK",
        subtype=body.maintenanceSubtype,
        defect_severity=body.severity or "Medium",
        traffic_impact_status=body.trafficImpactStatus,
        asset_condition=body.assetCondition or "PREVENTIVE",
        overdue_days=body.overdueDays or 0,
        is_emergency=bool(body.isEmergency),
        corridor=body.corridor
    )
    calc_priority = prio_result["priorityScore"]
    calc_band = prio_result["priorityBand"]
    calc_breakdown = prio_result["breakdown"]
    calc_rationale = prio_result["rationale"]
    calc_reasons = prio_result["reasons"]
    calc_version = prio_result.get("engineVersion", "3.0")
    calc_time = datetime.utcnow()

    new_id = f"TSK-{uuid.uuid4().hex[:6].upper()}"
    req_date = parse_date_only(body.requestedDate or body.preferredDate or body.nominatedDate)
    dur_hours = float(body.durationHours or 2.5)
    dept = body.department or current_user.get("department") or "Engineering"
    creator_username = current_user.get("username", "dept.engineer")
    creator_id = current_user.get("id", "USR-02")
    creator_name = current_user.get("name", "Department Officer")
    start_time = body.plannedStartTime or "01:30"
    end_time = body.plannedEndTime or "04:30"

    new_task = TaskDB(
        id=new_id,
        source="MANUAL",
        division_id=body.divisionId or "DLI",
        section_name=body.sectionName or body.corridor or "NDLS-GZB",
        line_type=body.lineType or "UP Main",
        station_from=body.stationFrom or "NDLS",
        station_to=body.stationTo or "GZB",
        corridor=body.corridor,
        location=body.location,
        maintenance_type=body.maintenanceType or "TRACK",
        maintenance_subtype=body.maintenanceSubtype,
        asset_condition=body.assetCondition or "PREVENTIVE",
        priority_reasons=calc_reasons,
        priority_score=calc_priority,
        priority_band=calc_band,
        priority_breakdown=calc_breakdown,
        priority_rationale=calc_rationale,
        priority_calculated_at=calc_time,
        priority_engine_version=calc_version,
        has_conflicts=False,
        conflict_ids=[],
        nominated_date=req_date,
        requested_date=req_date,
        planned_start_time=start_time,
        planned_end_time=end_time,
        preferred_window=body.preferredWindow or f"{start_time} - {end_time}",
        demanded_duration_mins=int(dur_hours * 60),
        duration_hours=dur_hours,
        demanded_time=f"{dur_hours} hrs",
        burst_duration_mins=0,
        requesting_dept=dept,
        department=dept,
        defect_type=body.defectType or "Track Geometry / Ballast Deficiency",
        block_purpose=body.blockPurpose or "Track & Overhead Maintenance",
        description=body.description,
        severity=body.severity or "Medium",
        severity_weight=4 if body.severity == "Critical" else (3 if body.severity == "High" else 2),
        overdue_days=body.overdueDays or 0,
        status="Pending",
        hitl_status="PENDING_REVIEW",
        traffic_impact_status=body.trafficImpactStatus or "Zero Delay / Regulated",
        requires_power_block=bool(body.requiresPowerBlock),
        requires_traffic_block=bool(body.requiresTrafficBlock),
        speed_restriction_kmph=body.speedRestrictionKmph or 30,
        track_machine_type=body.trackMachineType,
        tower_wagon_required=bool(body.towerWagonRequired),
        material_train_required=bool(body.materialTrainRequired),
        signalling_disconnection_required=bool(body.signallingDisconnectionRequired),
        ohe_isolation_required=bool(body.oheIsolationRequired),
        rule_citation_ref=body.ruleCitationRef,
        wtt_window_id=body.wttWindowId,
        notes=body.notes,
        created_by=creator_username,
        created_by_user_id=creator_id,
        created_by_name=creator_name,
        created_at=datetime.utcnow()
    )

    db.add(new_task)

    # 2. Deterministic Conflict Detection Before Approval
    existing_active = db.query(TaskDB).filter(
        TaskDB.status.notin_(["Cancelled", "Rejected"])
    ).all()
    existing_dicts = [t.to_dict() for t in existing_active]
    candidate_dict = new_task.to_dict()


    detected_conflicts = []
    conflict_obj_ids = []

    for other_dict in existing_dicts:
        c = evaluate_two_tasks_conflict(candidate_dict, other_dict)
        if c:
            detected_conflicts.append(c)
            conflict_obj_ids.append(c["id"])

            conf_record = ConflictDB(
                id=c["id"],
                corridor=c["corridor"],
                date=c["date"],
                location=c.get("location") or new_task.location,
                task_ids=c["taskIds"],
                departments=c["departments"],
                conflict_type=c["conflictType"],
                reason=c["reason"],
                description=c["description"],
                severity=c["severity"],
                status="Open",
                resolution_method=c["resolutionMethod"],
                resolution=c["resolution"]
            )
            db.add(conf_record)

            # Update the existing clashing task record
            other_task_rec = db.query(TaskDB).filter(TaskDB.id == other_dict["id"]).first()
            if other_task_rec:
                other_task_rec.has_conflicts = True
                curr_cids = list(other_task_rec.conflict_ids or [])
                if c["id"] not in curr_cids:
                    curr_cids.append(c["id"])
                    other_task_rec.conflict_ids = curr_cids

    if detected_conflicts:
        new_task.has_conflicts = True
        new_task.conflict_ids = conflict_obj_ids

    # 3. Audit Log Entry
    audit_desc = (
        f"Block requisition {new_id} created by {creator_name} ({user_role}) for {dept} "
        f"on corridor {new_task.corridor} ({new_task.location}). System Priority Score: {calc_priority}."
    )
    if detected_conflicts:
        audit_desc += f" ⚠ ATTENTION: {len(detected_conflicts)} immediate corridor conflict(s) detected."

    audit = AuditLogDB(
        user_id=creator_id,
        action="TASK_CREATED",
        resource_type="Task",
        resource_id=new_id,
        details=audit_desc,
        timestamp=datetime.utcnow()
    )
    db.add(audit)

    # 4. Admin & Controller Targeted Notification
    notif_type = "critical" if detected_conflicts else "info"
    notif_title = f"⚠ Conflict Detected: {new_id}" if detected_conflicts else f"New Block Request: {new_id}"
    notif_msg = (
        f"Requisition {new_id} ({dept}) submitted for {req_date} {start_time}-{end_time} on {new_task.corridor}. "
        f"{len(detected_conflicts)} conflict(s) flagged for controller review."
        if detected_conflicts else
        f"New block request {new_id} submitted by {creator_name} ({dept}) on {new_task.corridor}. System Priority: {calc_priority}."
    )

    admin_notif_id = f"NOTIF-{uuid.uuid4().hex[:8].upper()}"
    admin_notif = NotificationDB(
        id=admin_notif_id,
        type=notif_type,
        title=notif_title,
        message=notif_msg,
        timestamp="Just now",
        read=False,
        category="Task",
        related_id=new_id,
        recipient_role="PLANNER_ADMIN",
        recipient_department="Operating & Traffic Planning",
        created_at=datetime.utcnow()
    )
    db.add(admin_notif)

    db.commit()
    db.refresh(new_task)

    # 5. Broadcast Real-Time Events
    task_dict = new_task.to_dict(user_role=user_role)
    admin_task_dict = new_task.to_dict(user_role="PLANNER_ADMIN")
    broadcast_event("REQUEST_CREATED", admin_task_dict)
    broadcast_event("TASK_CREATED", admin_task_dict)
    broadcast_event("NOTIFICATION_CREATED", admin_notif.to_dict())
    for conf in detected_conflicts:
        broadcast_event("CONFLICT_DETECTED", conf)
    broadcast_event("METRICS_UPDATED", {"reason": "REQUEST_CREATED"})

    return task_dict


@router.put("/{task_id}", response_model=dict)
def update_task(task_id: str, body: dict, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    task = db.query(TaskDB).filter(TaskDB.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found in database.")

    user_role = current_user.get("role", "")

    # Strictly protect hitl_status against unauthorized manipulation
    if "hitlStatus" in body or "hitl_status" in body:
        new_hitl = body.get("hitlStatus") or body.get("hitl_status")
        if new_hitl != task.hitl_status:
            if user_role not in ["PLANNER_ADMIN", "FIELD_CONTROLLER"]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Unauthorized: Only designated Section Controllers and Sr. DOMs can alter HITL review states."
                )

    if "description" in body:
        task.description = body["description"]
    if "location" in body:
        task.location = body["location"]
    if "severity" in body:
        task.severity = body["severity"]
    if "maintenanceType" in body:
        task.maintenance_type = body["maintenanceType"]
    if "maintenanceSubtype" in body:
        task.maintenance_subtype = body["maintenanceSubtype"]
    if "status" in body and user_role in ["PLANNER_ADMIN", "FIELD_CONTROLLER"]:
        task.status = body["status"]
    if "durationHours" in body:
        task.duration_hours = float(body["durationHours"])
        task.demanded_duration_mins = int(task.duration_hours * 60)
        task.demanded_time = f"{task.duration_hours} hrs"
    if "preferredWindow" in body:
        task.preferred_window = body["preferredWindow"]
    if "plannedStartTime" in body:
        task.planned_start_time = body["plannedStartTime"]
    if "plannedEndTime" in body:
        task.planned_end_time = body["plannedEndTime"]
    if "speedRestrictionKmph" in body:
        task.speed_restriction_kmph = int(body["speedRestrictionKmph"])
    if "trackMachineType" in body:
        task.track_machine_type = body["trackMachineType"]
    if "towerWagonRequired" in body:
        task.tower_wagon_required = bool(body["towerWagonRequired"])
    if "materialTrainRequired" in body:
        task.material_train_required = bool(body["materialTrainRequired"])
    if "signallingDisconnectionRequired" in body:
        task.signalling_disconnection_required = bool(body["signallingDisconnectionRequired"])
    if "oheIsolationRequired" in body:
        task.ohe_isolation_required = bool(body["oheIsolationRequired"])
    if "ruleCitationRef" in body:
        task.rule_citation_ref = body["ruleCitationRef"]
    if "wttWindowId" in body:
        task.wtt_window_id = body["wttWindowId"]

    # Recalculate deterministic priority server-side (ignore any client-provided priority score)
    prio_res = calculate_system_priority(
        maintenance_type=task.maintenance_type or "TRACK",
        subtype=task.maintenance_subtype,
        defect_severity=task.severity,
        traffic_impact_status=task.traffic_impact_status,
        asset_condition=task.asset_condition or "PREVENTIVE",
        overdue_days=task.overdue_days or 0,
        corridor=task.corridor
    )
    task.priority_score = prio_res["priorityScore"]
    task.priority_band = prio_res["priorityBand"]
    task.priority_breakdown = prio_res["breakdown"]
    task.priority_rationale = prio_res["rationale"]
    task.priority_reasons = prio_res["reasons"]
    task.priority_calculated_at = datetime.utcnow()
    task.priority_engine_version = prio_res.get("engineVersion", "3.0")

    task.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(task)

    broadcast_event("TASK_UPDATED", task.to_dict(user_role="PLANNER_ADMIN"))
    broadcast_event("METRICS_UPDATED", {"reason": "TASK_UPDATED"})

    return task.to_dict(user_role=user_role)



@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: str, db: Session = Depends(get_db)):
    task = db.query(TaskDB).filter(TaskDB.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found in database.")

    db.delete(task)
    db.commit()

    broadcast_event("TASK_DELETED", {"id": task_id})
    broadcast_event("METRICS_UPDATED", {"reason": "TASK_DELETED"})
    return None
