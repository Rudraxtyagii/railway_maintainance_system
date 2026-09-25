"""
Official Indian Railways Dispatch Forms Generator
Implements:
  1. Form T/409: Caution Order (Speed Restrictions, Location, Work Scope)
  2. Form T/351: S&T Disconnection / Reconnection Notice
  3. Form PTW: Permit to Work (25kV OHE Traction Electrical Isolation)
"""
import uuid
from datetime import datetime
from typing import Dict, Any


def generate_form_t409(
    division: str = "Delhi Division (Northern Railway)",
    corridor: str = "NDLS-GZB",
    direction: str = "UP Main Line",
    location: str = "Km 22/4 - 24/0 (Ghaziabad West Junction)",
    speed_restriction_kmph: int = 30,
    reason: str = "Continuous Tamping (CSM) & Ballast Consolidation",
    valid_from: str = "01:30 IST",
    valid_to: str = "04:00 IST",
    controller_name: str = "Surendra Kumar (Chief Section Controller)"
) -> Dict[str, Any]:
    """
    Generates official Form T/409 Caution Order.
    """
    order_id = f"T409-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
    return {
        "formType": "FORM_T_409",
        "title": "INDIAN RAILWAYS CAUTION ORDER (FORM T/409)",
        "orderNumber": order_id,
        "issuingAuthority": "Section Controller / Station Master",
        "railwayZone": "Northern Railway",
        "division": division,
        "corridor": corridor,
        "direction": direction,
        "locationBetweenKm": location,
        "speedRestrictionKmph": speed_restriction_kmph,
        "normalSpeedKmph": 110,
        "reasonForRestriction": reason,
        "operationalWindow": f"{valid_from} to {valid_to}",
        "authorizedBy": controller_name,
        "dispatchStatus": "ISSUED_TO_LOCO_PILOTS_AND_GUARDS",
        "digitalSignature": f"IR-CRIS-T409-{uuid.uuid4().hex[:12].upper()}",
        "generatedAt": datetime.utcnow().isoformat() + "Z"
    }


def generate_form_t351(
    station: str = "Sahibabad Junction (SBB)",
    gear_id: str = "Point Machine 104-A / Track Circuit 104T",
    disconnection_time: str = "01:30 IST",
    reconnection_time: str = "04:00 IST",
    snt_inspector: str = "Vikramaditya Rao (Sr. DSTE)",
    station_master: str = "A. K. Mishra (SM / SBB)"
) -> Dict[str, Any]:
    """
    Generates official Form T/351 S&T Disconnection Notice.
    """
    memo_id = f"T351-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
    return {
        "formType": "FORM_T_351",
        "title": "S&T DISCONNECTION / RECONNECTION NOTICE (FORM T/351)",
        "memoNumber": memo_id,
        "station": station,
        "gearDisconnected": gear_id,
        "disconnectionTime": disconnection_time,
        "expectedReconnectionTime": reconnection_time,
        "facingPointClamped": True,
        "padlockedWithMasterKey": True,
        "sntInspectorSignature": snt_inspector,
        "stationMasterSignature": station_master,
        "status": "DISCONNECTION_SANCTIONED",
        "digitalVerification": f"IR-SNT-T351-{uuid.uuid4().hex[:12].upper()}",
        "generatedAt": datetime.utcnow().isoformat() + "Z"
    }
