"""
Authoritative Corridors, Location Registry & Maintenance Taxonomy Router (v3.0)
Serves structured location hierarchy and domain maintenance categories.
"""
from typing import List, Optional, Dict, Any

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.db_models import CorridorDB, CorridorWindowDB
from app.data import CORRIDOR_WINDOWS, CORRIDORS
from app.models import Corridor, CorridorWindow
from app.domain.railway_registry import (
    get_location_hierarchy,
    get_corridor_sections,
    STRUCTURED_MAINTENANCE_TAXONOMY,
)

router = APIRouter(prefix="/api/corridors", tags=["Corridors"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=List[dict])
def list_corridors(db: Session = Depends(get_db)):
    corridors = db.query(CorridorDB).all()
    if corridors:
        return [c.to_dict() for c in corridors]
    return CORRIDORS


@router.get("/locations/hierarchy", response_model=Dict[str, Any])
def get_locations_hierarchy_endpoint():
    """
    Returns the authoritative persistent Indian Railways location hierarchy:
    Zone -> Division -> Corridor -> Section -> Station -> Track/Asset.
    Guaranteed deterministic and non-random.
    """
    return get_location_hierarchy()


@router.get("/taxonomy", response_model=Dict[str, Any])
def get_maintenance_taxonomy_endpoint():
    """
    Returns structured Indian Railways maintenance taxonomy:
    Category -> Subtype -> Default Durations, Traffic/Power Isolation, and Rules.
    """
    return STRUCTURED_MAINTENANCE_TAXONOMY


@router.get("/{corridor_code}/sections", response_model=Dict[str, Any])
def get_corridor_sections_endpoint(corridor_code: str):
    """
    Returns sections, stations, lines, and assets for a given corridor.
    """
    data = get_corridor_sections(corridor_code.upper())
    if not data:
        raise HTTPException(status_code=404, detail=f"Corridor '{corridor_code}' not found in registry.")
    return data


@router.get("/windows", response_model=List[dict])
def list_corridor_windows(
    corridor: Optional[str] = Query(None),
    date: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(CorridorWindowDB)
    if corridor and corridor.upper() != "ALL":
        query = query.filter(CorridorWindowDB.corridor.ilike(f"%{corridor}%"))
    if date:
        query = query.filter(CorridorWindowDB.date == date)
    if status and status.upper() != "ALL":
        query = query.filter(CorridorWindowDB.status.ilike(f"%{status}%"))

    windows = query.all()
    if windows:
        return [w.to_dict() for w in windows]

    # Obtain authoritative timetable-derived windows
    from app.domain.timetable import derive_timetable_windows
    c_target = corridor if (corridor and corridor.upper() != "ALL") else "NDLS-GZB"
    d_target = date or "2026-09-26"
    derived, wtt_status = derive_timetable_windows(c_target, d_target)
    if wtt_status == "DATA_INSUFFICIENT_FOR_SCHEDULING":
        return []
    return derived


@router.get("/timetable/view", response_model=Dict[str, Any])
def get_official_timetable_view(
    corridor: str = Query("NDLS-GZB"),
    line: Optional[str] = Query(None)
):
    """
    Returns official Indian Railways Working Time Table (WTT) train paths,
    section occupancy intervals, and designated maintenance margins for the corridor.
    """
    from app.domain.timetable import get_official_trains_for_corridor, OFFICIAL_SECTIONS
    corr_key = str(corridor if isinstance(corridor, str) else "NDLS-GZB").upper()
    line_key = line if isinstance(line, str) else None
    sec = OFFICIAL_SECTIONS.get(corr_key)
    trains = get_official_trains_for_corridor(corr_key)
    if line_key and line_key.upper() != "ALL":
        trains = [t for t in trains if line_key.lower() in t.get("line", "").lower()]

    return {
        "corridor": corr_key,
        "corridorName": sec["name"] if sec else f"{corr_key} Trunk",
        "wttReference": sec["wttReference"] if sec else "Official Railway Working Time Table",
        "maxSpeedKmph": sec["maxSpeedKmph"] if sec else 130,
        "blockSystem": sec["blockSystem"] if sec else "Automatic Block",
        "trainsCount": len(trains),
        "trainPaths": trains
    }
