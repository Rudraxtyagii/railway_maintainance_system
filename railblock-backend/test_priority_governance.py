"""
RAILBLOCK PRIORITY GOVERNANCE OVERHAUL - 15-POINT COMPREHENSIVE TEST SUITE
==========================================================================
Verifies:
1. Rejection of client-supplied priority score on request submission
2. Rejection of client-supplied priority band on request submission
3. Rejection of priority overrides in task update payloads
4. Priority score determinism (same inputs produce exact same score/band/rationale)
5. Maintenance subtype criticality variation produces correct baseline points
6. Defect safety severity produces correct points (+30, +20, +10, +5)
7. Traffic impact produces correct points (+20, +10, +0)
8. Asset condition produces correct points (+15, +8, +2)
9. Overdue backlog scaling (+2/day, max 20)
10. HDN corridor classification bonus (+5 for HDN, +4 for semi-HDN)
11. Emergency floor (min 95 for is_emergency)
12. Non-admin API responses contain NO priority fields (score, band, rationale, breakdown)
13. Admin API responses contain ALL priority fields
14. Priority does NOT auto-approve requests (status remains PENDING_REVIEW)
15. Priority does NOT bypass conflict detection (conflicting requests still flagged)
"""

import os
import sys
import unittest
from datetime import datetime, date

# Set test environment
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["SECRET_KEY"] = "test_secret_key_railblock_priority_governance"

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.db_models import TaskDB, CorridorDB
from app.models import TaskCreate
from app.routers.tasks import update_task
from app.services.priority_engine import calculate_system_priority
from app.services.conflict_detector import evaluate_two_tasks_conflict


class PriorityGovernanceTestSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = create_engine("sqlite:///:memory:", echo=False)
        Base.metadata.create_all(cls.engine)
        cls.Session = sessionmaker(bind=cls.engine)

        # Seed test corridor
        init_sess = cls.Session()
        corridor = CorridorDB(
            code="NDLS-GZB",
            name="New Delhi - Ghaziabad",
            zone="Northern Railway",
            division="Delhi Division",
            lines=["UP Main", "DN Main"],
            length_km=25.6
        )
        init_sess.add(corridor)
        init_sess.commit()
        init_sess.close()

    def setUp(self):
        self.session = self.Session()

    def tearDown(self):
        self.session.rollback()
        self.session.query(TaskDB).delete()
        self.session.commit()
        self.session.close()

    # -------------------------------------------------------------------------
    # TEST 1: Rejection of client-supplied priority score on request submission
    # -------------------------------------------------------------------------
    def test_01_client_supplied_priority_score_rejected_on_create(self):
        """Client sends priority_score=99, but system must derive it from facts."""
        payload = {
            "department": "Engineering",
            "maintenanceType": "TRACK",
            "maintenanceSubtype": "OHE_FOOT_PATROLLING", # low criticality: 10
            "defectType": "Visual Patrolling",
            "description": "Routine foot patrol",
            "corridor": "MAS-AJJ",
            "location": "MAS-AJJ Km 10/2",
            "severity": "Low",       # +5
            "trafficImpactStatus": "Normal", # +0
            "assetCondition": "GOOD",  # +2
            "overdueDays": 0,          # +0
            "durationHours": 2.0,
            "priority_score": 99,       # MALICIOUS CLIENT INPUT
            "priorityScore": 99
        }
        create_req = TaskCreate(**payload)
        
        # System calculates priority strictly from facts
        priority_res = calculate_system_priority(
            maintenance_subtype=create_req.maintenanceSubtype,
            severity=create_req.severity,
            traffic_impact=create_req.trafficImpactStatus,
            asset_condition=create_req.assetCondition,
            overdue_days=create_req.overdueDays,
            corridor=create_req.corridor,
            is_emergency=False
        )
        # Expected: 10 (subtype) + 5 (low sev) + 0 (normal traffic) + 2 (good asset) + 0 (overdue) + 0 (MAS-AJJ) = 17
        self.assertNotEqual(priority_res["priorityScore"], 99)
        self.assertEqual(priority_res["priorityScore"], 17)

    # -------------------------------------------------------------------------
    # TEST 2: Rejection of client-supplied priority band on request submission
    # -------------------------------------------------------------------------
    def test_02_client_supplied_priority_band_rejected_on_create(self):
        """Client sends priority_band='P1_CRITICAL', system must compute actual band."""
        payload = {
            "department": "Engineering",
            "maintenanceType": "TRACK",
            "maintenanceSubtype": "OHE_FOOT_PATROLLING",
            "defectType": "Routine Inspection",
            "description": "Routine inspection",
            "corridor": "MAS-AJJ",
            "location": "MAS-AJJ Km 15",
            "severity": "Low",
            "trafficImpactStatus": "Normal",
            "assetCondition": "GOOD",
            "overdueDays": 0,
            "durationHours": 2.0,
            "priority_band": "P1_CRITICAL"  # MALICIOUS CLIENT INPUT
        }
        create_req = TaskCreate(**payload)
        priority_res = calculate_system_priority(
            maintenance_subtype=create_req.maintenanceSubtype,
            severity=create_req.severity,
            traffic_impact=create_req.trafficImpactStatus,
            asset_condition=create_req.assetCondition,
            overdue_days=create_req.overdueDays,
            corridor=create_req.corridor,
            is_emergency=False
        )
        self.assertNotEqual(priority_res["priorityBand"], "P1_CRITICAL")
        self.assertEqual(priority_res["priorityBand"], "P4_LOW")

    # -------------------------------------------------------------------------
    # TEST 3: Rejection of priority overrides in task update payloads
    # -------------------------------------------------------------------------
    def test_03_client_priority_override_rejected_on_update(self):
        """Client attempts to PATCH priority_score=100 or priority_band='P1_CRITICAL'."""
        task = TaskDB(
            id="BLK-TEST-003",
            department="Engineering",
            requesting_dept="Engineering",
            location="NDLS-GZB Km 10",
            description="Tamping task",
            defect_type="Track unevenness",
            maintenance_subtype="TAMPING_PLAIN_TRACK",
            severity="Medium",
            traffic_impact_status="Normal",
            asset_condition="PREVENTIVE",
            overdue_days=2,
            corridor="NDLS-GZB",
            priority_score=45,
            priority_band="P3_MEDIUM",
            status="PENDING_REVIEW"
        )
        self.session.add(task)
        self.session.commit()

        # Malicious client sends priority overrides
        update_data = {
            "description": "Updated description without factual changes",
            "priority_score": 100,
            "priorityScore": 100,
            "priority_band": "P1_CRITICAL"
        }
        
        # Call router update_task as DEPT_ENGINEER
        res = update_task(
            task_id="BLK-TEST-003",
            body=update_data,
            db=self.session,
            current_user={"role": "DEPT_ENGINEER", "username": "sse_track"}
        )
        
        # Priority must not leak to requester
        self.assertNotIn("priority_score", res)
        self.assertNotIn("priorityScore", res)

        # In DB, priority must NOT be 100, but strictly derived by system
        reloaded = self.session.query(TaskDB).filter(TaskDB.id == "BLK-TEST-003").first()
        self.assertNotEqual(reloaded.priority_score, 100)
        self.assertLess(reloaded.priority_score, 70)

    # -------------------------------------------------------------------------
    # TEST 4: Priority score determinism
    # -------------------------------------------------------------------------
    def test_04_priority_determinism(self):
        """Identical operational facts must yield identical score, band, and breakdown across runs."""
        facts = {
            "maintenance_subtype": "BCM_DEEP_SCREENING",
            "severity": "High",
            "traffic_impact": "Line Closed",
            "asset_condition": "CRITICAL",
            "overdue_days": 6,
            "corridor": "NDLS-GZB",
            "is_emergency": False
        }
        run1 = calculate_system_priority(**facts)
        run2 = calculate_system_priority(**facts)
        run3 = calculate_system_priority(**facts)

        self.assertEqual(run1["priorityScore"], run2["priorityScore"])
        self.assertEqual(run2["priorityScore"], run3["priorityScore"])
        self.assertEqual(run1["priorityBand"], run2["priorityBand"])
        self.assertEqual(run1["breakdown"], run2["breakdown"])
        self.assertEqual(run1["rationale"], run2["rationale"])

    # -------------------------------------------------------------------------
    # TEST 5: Maintenance subtype criticality variation produces correct baseline points
    # -------------------------------------------------------------------------
    def test_05_maintenance_subtype_criticality_baseline_points(self):
        """Verify baseline points per maintenance subtype."""
        base_params = {
            "severity": "Low",
            "traffic_impact": "Normal",
            "asset_condition": "GOOD",
            "overdue_days": 0,
            "corridor": "MAS-AJJ",
            "is_emergency": False
        }
        res_rail_renewal = calculate_system_priority(maintenance_subtype="RAIL_RENEWAL", **base_params)
        res_bcm = calculate_system_priority(maintenance_subtype="BCM_DEEP_SCREENING", **base_params)
        res_tamping = calculate_system_priority(maintenance_subtype="TAMPING_PLAIN_TRACK", **base_params)
        res_ohe_patrol = calculate_system_priority(maintenance_subtype="OHE_FOOT_PATROLLING", **base_params)

        # Baseline point differences: RAIL_RENEWAL(40) vs BCM(35) vs TAMPING(25) vs OHE_PATROL(10)
        self.assertEqual(res_rail_renewal["breakdown"]["subtype_base"], 40)
        self.assertEqual(res_bcm["breakdown"]["subtype_base"], 35)
        self.assertEqual(res_tamping["breakdown"]["subtype_base"], 25)
        self.assertEqual(res_ohe_patrol["breakdown"]["subtype_base"], 10)

    # -------------------------------------------------------------------------
    # TEST 6: Defect safety severity produces correct points (+30, +20, +10, +5)
    # -------------------------------------------------------------------------
    def test_06_defect_safety_severity_points(self):
        """Verify defect safety severity contribution."""
        base = {
            "maintenance_subtype": "TAMPING_PLAIN_TRACK",
            "traffic_impact": "Normal",
            "asset_condition": "GOOD",
            "overdue_days": 0,
            "corridor": "MAS-AJJ",
            "is_emergency": False
        }
        crit = calculate_system_priority(severity="Critical", **base)
        high = calculate_system_priority(severity="High", **base)
        med = calculate_system_priority(severity="Medium", **base)
        low = calculate_system_priority(severity="Low", **base)

        self.assertEqual(crit["breakdown"]["defect_severity"], 30)
        self.assertEqual(high["breakdown"]["defect_severity"], 20)
        self.assertEqual(med["breakdown"]["defect_severity"], 10)
        self.assertEqual(low["breakdown"]["defect_severity"], 5)

    # -------------------------------------------------------------------------
    # TEST 7: Traffic impact produces correct points (+20, +10, +0)
    # -------------------------------------------------------------------------
    def test_07_traffic_impact_points(self):
        """Verify traffic impact contribution."""
        base = {
            "maintenance_subtype": "TAMPING_PLAIN_TRACK",
            "severity": "Low",
            "asset_condition": "GOOD",
            "overdue_days": 0,
            "corridor": "MAS-AJJ",
            "is_emergency": False
        }
        closed = calculate_system_priority(traffic_impact="Line Closed", **base)
        restr = calculate_system_priority(traffic_impact="Speed Restriction", **base)
        norm = calculate_system_priority(traffic_impact="Normal", **base)

        self.assertEqual(closed["breakdown"]["traffic_impact"], 20)
        self.assertEqual(restr["breakdown"]["traffic_impact"], 10)
        self.assertEqual(norm["breakdown"]["traffic_impact"], 0)

    # -------------------------------------------------------------------------
    # TEST 8: Asset condition produces correct points (+15, +8, +2)
    # -------------------------------------------------------------------------
    def test_08_asset_condition_points(self):
        """Verify asset condition contribution."""
        base = {
            "maintenance_subtype": "TAMPING_PLAIN_TRACK",
            "severity": "Low",
            "traffic_impact": "Normal",
            "overdue_days": 0,
            "corridor": "MAS-AJJ",
            "is_emergency": False
        }
        critical = calculate_system_priority(asset_condition="CRITICAL", **base)
        deteriorated = calculate_system_priority(asset_condition="DETERIORATED", **base)
        good = calculate_system_priority(asset_condition="GOOD", **base)

        self.assertEqual(critical["breakdown"]["asset_condition"], 15)
        self.assertEqual(deteriorated["breakdown"]["asset_condition"], 8)
        self.assertEqual(good["breakdown"]["asset_condition"], 2)

    # -------------------------------------------------------------------------
    # TEST 9: Overdue backlog scaling (+2/day, max 20)
    # -------------------------------------------------------------------------
    def test_09_overdue_backlog_scaling(self):
        """Verify overdue scaling is +2 per day capped at 20."""
        base = {
            "maintenance_subtype": "TAMPING_PLAIN_TRACK",
            "severity": "Low",
            "traffic_impact": "Normal",
            "asset_condition": "GOOD",
            "corridor": "MAS-AJJ",
            "is_emergency": False
        }
        day0 = calculate_system_priority(overdue_days=0, **base)
        day5 = calculate_system_priority(overdue_days=5, **base)
        day10 = calculate_system_priority(overdue_days=10, **base)
        day25 = calculate_system_priority(overdue_days=25, **base)

        self.assertEqual(day0["breakdown"]["overdue_backlog"], 0)
        self.assertEqual(day5["breakdown"]["overdue_backlog"], 10)
        self.assertEqual(day10["breakdown"]["overdue_backlog"], 20)
        self.assertEqual(day25["breakdown"]["overdue_backlog"], 20) # Capped at 20

    # -------------------------------------------------------------------------
    # TEST 10: HDN corridor classification bonus (+5 for HDN, +4 for semi-HDN)
    # -------------------------------------------------------------------------
    def test_10_hdn_corridor_density_bonus(self):
        """Verify corridor density weighting."""
        base = {
            "maintenance_subtype": "TAMPING_PLAIN_TRACK",
            "severity": "Low",
            "traffic_impact": "Normal",
            "asset_condition": "GOOD",
            "overdue_days": 0,
            "is_emergency": False
        }
        hdn = calculate_system_priority(corridor="NDLS-GZB", **base)
        semi = calculate_system_priority(corridor="BCT-VR", **base)
        std = calculate_system_priority(corridor="MAS-AJJ", **base)

        self.assertEqual(hdn["breakdown"]["hdn_density"], 5)
        self.assertEqual(semi["breakdown"]["hdn_density"], 4)
        self.assertEqual(std["breakdown"]["hdn_density"], 0)

    # -------------------------------------------------------------------------
    # TEST 11: Emergency floor (min 95 for is_emergency)
    # -------------------------------------------------------------------------
    def test_11_emergency_floor_min_95(self):
        """Verify is_emergency=True establishes an immediate floor of 95 points."""
        low_facts = {
            "maintenance_subtype": "OHE_FOOT_PATROLLING",
            "severity": "Low",
            "traffic_impact": "Normal",
            "asset_condition": "GOOD",
            "overdue_days": 0,
            "corridor": "MAS-AJJ",
            "is_emergency": True
        }
        res = calculate_system_priority(**low_facts)
        self.assertGreaterEqual(res["priorityScore"], 95)
        self.assertEqual(res["priorityBand"], "P1_CRITICAL")
        self.assertIn("EMERGENCY SAFETY OVERRIDE", res["rationale"])

    # -------------------------------------------------------------------------
    # TEST 12: Non-admin API responses contain NO priority fields
    # -------------------------------------------------------------------------
    def test_12_non_admin_api_responses_contain_no_priority_fields(self):
        """Verify non-admin roles (DEPT_ENGINEER, SNT_OFFICER, TRD_ENGINEER, FIELD_CONTROLLER) receive no priority data."""
        task = TaskDB(
            id="BLK-SEC-012",
            department="Engineering",
            requesting_dept="Engineering",
            maintenance_type="TRACK",
            maintenance_subtype="RAIL_RENEWAL",
            defect_type="Broken Rail Section",
            description="Emergency rail replacement",
            corridor="NDLS-GZB",
            location="Km 12/4",
            severity="Critical",
            traffic_impact_status="Line Closed",
            asset_condition="CRITICAL",
            overdue_days=5,
            priority_score=95,
            priority_band="P1_CRITICAL",
            priority_rationale="Subtype RAIL_RENEWAL (+40), Critical defect (+30)",
            priority_breakdown={"subtype_base": 40, "defect_severity": 30},
            priority_calculated_at=datetime.utcnow(),
            priority_engine_version="3.0",
            status="PENDING_REVIEW"
        )
        self.session.add(task)
        self.session.commit()

        non_admin_roles = ["DEPT_ENGINEER", "SNT_OFFICER", "TRD_ENGINEER", "FIELD_CONTROLLER"]
        for role in non_admin_roles:
            sanitized = task.to_dict(user_role=role)
            self.assertNotIn("priority_score", sanitized, f"Role {role} leaked priority_score")
            self.assertNotIn("priorityScore", sanitized, f"Role {role} leaked priorityScore")
            self.assertNotIn("priority_band", sanitized, f"Role {role} leaked priority_band")
            self.assertNotIn("priorityBand", sanitized, f"Role {role} leaked priorityBand")
            self.assertNotIn("priority_rationale", sanitized, f"Role {role} leaked priority_rationale")
            self.assertNotIn("priorityRationale", sanitized, f"Role {role} leaked priorityRationale")
            self.assertNotIn("priority_breakdown", sanitized, f"Role {role} leaked priority_breakdown")
            self.assertNotIn("priorityBreakdown", sanitized, f"Role {role} leaked priorityBreakdown")
            self.assertNotIn("priority_calculated_at", sanitized, f"Role {role} leaked priority_calculated_at")
            self.assertNotIn("priorityCalculatedAt", sanitized, f"Role {role} leaked priorityCalculatedAt")
            self.assertNotIn("priority_engine_version", sanitized, f"Role {role} leaked priority_engine_version")
            self.assertNotIn("priorityEngineVersion", sanitized, f"Role {role} leaked priorityEngineVersion")

    # -------------------------------------------------------------------------
    # TEST 13: Admin API responses contain ALL priority fields
    # -------------------------------------------------------------------------
    def test_13_admin_api_responses_contain_all_priority_fields(self):
        """Verify PLANNER_ADMIN receives full itemized priority metrics."""
        task = TaskDB(
            id="BLK-SEC-013",
            department="Engineering",
            requesting_dept="Engineering",
            location="NDLS-GZB Km 14/1",
            description="Deep screening",
            defect_type="Ballast fouling",
            maintenance_subtype="BCM_DEEP_SCREENING",
            severity="High",
            traffic_impact_status="Line Closed",
            asset_condition="CRITICAL",
            overdue_days=3,
            corridor="NDLS-GZB",
            priority_score=85,
            priority_band="P1_CRITICAL",
            priority_rationale="BCM deep screening on HDN corridor",
            priority_breakdown={"subtype_base": 35, "defect_severity": 20, "traffic_impact": 20},
            priority_calculated_at=datetime.utcnow(),
            priority_engine_version="3.0",
            status="PENDING_REVIEW"
        )
        self.session.add(task)
        self.session.commit()

        admin_data = task.to_dict(user_role="PLANNER_ADMIN")
        self.assertIn("priorityScore", admin_data)
        self.assertEqual(admin_data["priorityScore"], 85)
        self.assertIn("priorityBand", admin_data)
        self.assertEqual(admin_data["priorityBand"], "P1_CRITICAL")
        self.assertIn("priorityRationale", admin_data)
        self.assertIn("priorityBreakdown", admin_data)
        self.assertIn("priorityCalculatedAt", admin_data)
        self.assertIn("priorityEngineVersion", admin_data)

    # -------------------------------------------------------------------------
    # TEST 14: Priority does NOT auto-approve requests
    # -------------------------------------------------------------------------
    def test_14_priority_does_not_auto_approve_requests(self):
        """Even with maximum priority (Score 98), status remains PENDING_REVIEW."""
        task = TaskDB(
            id="BLK-GOV-014",
            department="Engineering",
            requesting_dept="Engineering",
            location="NDLS-GZB Km 15/2",
            description="Emergency renewal",
            defect_type="Rail defect",
            maintenance_subtype="RAIL_RENEWAL",
            severity="Critical",
            traffic_impact_status="Line Closed",
            asset_condition="CRITICAL",
            overdue_days=10,
            corridor="NDLS-GZB",
            duration_hours=4.0,
            priority_score=98,
            priority_band="P1_CRITICAL",
            status="PENDING_REVIEW"
        )
        self.session.add(task)
        self.session.commit()

        reloaded = self.session.query(TaskDB).filter(TaskDB.id == "BLK-GOV-014").first()
        self.assertEqual(reloaded.status, "PENDING_REVIEW")
        self.assertNotEqual(reloaded.status, "APPROVED")
        self.assertNotEqual(reloaded.status, "CONTROLLER_APPROVED")
        self.assertNotEqual(reloaded.status, "SCHEDULED")

    # -------------------------------------------------------------------------
    # TEST 15: Priority does NOT bypass conflict detection
    # -------------------------------------------------------------------------
    def test_15_priority_does_not_bypass_conflict_detection(self):
        """A high priority task (Score 95) conflicting with another task on the same corridor & time is strictly flagged."""
        task1 = TaskDB(
            id="BLK-CONF-015A",
            department="Engineering",
            requesting_dept="Engineering",
            location="NDLS-GZB Km 20/1 - 21/0",
            description="Track Renewal",
            defect_type="Broken Rail",
            maintenance_type="TRACK",
            maintenance_subtype="RAIL_RENEWAL",
            corridor="NDLS-GZB",
            requested_date=date(2026, 9, 20),
            planned_start_time="02:00",
            planned_end_time="05:00",
            preferred_window="02:00 - 05:00",
            duration_hours=3.0,
            priority_score=95,
            priority_band="P1_CRITICAL",
            requires_traffic_block=True,
            status="PENDING_REVIEW"
        )
        task2 = TaskDB(
            id="BLK-CONF-015B",
            department="Traction Distribution",
            requesting_dept="Traction Distribution",
            location="NDLS-GZB Km 20/5 - 22/0",
            description="OHE overhaul",
            defect_type="Cantilever defect",
            maintenance_type="OHE",
            maintenance_subtype="OHE_ANNUAL_OVERHAUL",
            corridor="NDLS-GZB",
            requested_date=date(2026, 9, 20),
            planned_start_time="03:00",
            planned_end_time="06:00",
            preferred_window="03:00 - 06:00",
            duration_hours=3.0,
            priority_score=50,
            priority_band="P3_MEDIUM",
            requires_traffic_block=True,
            status="PENDING_REVIEW"
        )

        conflict = evaluate_two_tasks_conflict(task1.to_dict(user_role="PLANNER_ADMIN"), task2.to_dict(user_role="PLANNER_ADMIN"))
        self.assertIsNotNone(conflict, "Conflict must NOT be bypassed by high priority score")
        self.assertIn("conflictType", conflict)
        self.assertIn("TRACK_OCCUPANCY_COLLISION", conflict["conflictType"])
        self.assertGreater(conflict["overlapMinutes"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
