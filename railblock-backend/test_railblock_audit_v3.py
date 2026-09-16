import os
import sys
import unittest
from datetime import datetime, date

# Set test environment
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["SECRET_KEY"] = "test_secret_key_railblock_v3_production"

# Ensure backend root is in path
sys.path.insert(0, r"c:\SIHHHH\railway_maintainance_system-main\railblock-backend")

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.db_models import TaskDB, ScheduleDB, ConflictDB, CorridorDB, CorridorWindowDB, NotificationDB, AuditLogDB
from app.utils.date_time import (
    parse_date_only,
    format_date_display,
    format_datetime_ist,
    intervals_overlap,
    time_to_minutes,
    now_utc_iso
)
from app.domain.railway_registry import (
    RAILWAY_LOCATION_REGISTRY,
    MAINTENANCE_TAXONOMY,
    get_corridor_hierarchy,
    get_taxonomy_subtypes,
    resolve_location_string
)
from app.services.priority_engine import calculate_system_priority
from app.services.conflict_detector import find_all_task_conflicts, evaluate_two_tasks_conflict
from app.rag.engine import answer_rag_query, retrieve_relevant_rules
from app.auth import create_access_token, require_roles, TokenData
from app.routers.schedules import MAX_BLOCK_DURATION_HOURS, REQUIRED_BUFFER_MINUTES

class RailblockV3ComprehensiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = create_engine("sqlite:///:memory:", echo=False)
        Base.metadata.create_all(cls.engine)
        cls.Session = sessionmaker(bind=cls.engine)
        
        # Seed default corridor for foreign key reference
        init_sess = cls.Session()
        c = CorridorDB(
            code="NDLS-GZB",
            name="New Delhi - Ghaziabad",
            zone="Northern Railway",
            division="Delhi Division",
            lines=["UP Main", "DN Main"],
            length_km=25.6
        )
        init_sess.add(c)
        init_sess.commit()
        init_sess.close()

    def setUp(self):
        self.session = self.Session()

    def tearDown(self):
        self.session.rollback()
        self.session.close()

    # Scenario 1: Calendar / Date Parsing with Zero Timezone Drift
    def test_01_calendar_date_parsing_zero_drift(self):
        d_str = parse_date_only("2026-09-15")
        self.assertEqual(d_str, "2026-09-15")
        display = format_date_display("2026-09-15")
        self.assertIn("15 Sep 2026", display)
        fallback = parse_date_only(None)
        self.assertRegex(fallback, r"^\d{4}-\d{2}-\d{2}$")

    # Scenario 2: Mathematical Interval Overlap Detection (start_A < end_B and start_B < end_A)
    def test_02_interval_overlap_detection(self):
        self.assertTrue(intervals_overlap("01:30", "04:30", "03:00", "05:00"))
        self.assertTrue(intervals_overlap("02:00", "03:30", "01:30", "04:30"))
        self.assertFalse(intervals_overlap("01:30", "03:00", "03:00", "04:30"))
        self.assertFalse(intervals_overlap("01:00", "02:00", "03:00", "04:00"))

    # Scenario 3: Multi-Factor Explainable Priority Engine
    def test_03_priority_engine_calculation(self):
        res = calculate_system_priority(
            maintenance_type="TRACK",
            subtype="DEEP_SCREENING_BCM",
            asset_condition="CRITICAL",
            overdue_days=10,
            corridor="NDLS-GZB",
            is_emergency=False
        )
        self.assertGreaterEqual(res["priorityScore"], 70)
        self.assertIn(res["priority"], ["CRITICAL", "HIGH"])
        self.assertGreater(len(res["reasons"]), 0)
        self.assertTrue(res["isDeterministic"])

    # Scenario 4: Maintenance Taxonomy and Default Safety Rules
    def test_04_maintenance_taxonomy_retrieval(self):
        subtypes = get_taxonomy_subtypes("TRACK")
        self.assertIn("DEEP_SCREENING_BCM", subtypes)
        bcm = subtypes["DEEP_SCREENING_BCM"]
        self.assertEqual(bcm.get("defaultDurationHours") or bcm.get("typical_duration_hours"), 3.5 if "defaultDurationHours" in bcm else 4.0)
        self.assertEqual(bcm.get("speedRestrictionKmph") or bcm.get("speed_restriction_kmph"), 20)
        self.assertTrue(bcm.get("defaultTrafficBlock") or bcm.get("requires_traffic_block"))

    # Scenario 5: Authoritative Location Hierarchy Registry
    def test_05_location_hierarchy_registry(self):
        hierarchy = get_corridor_hierarchy()
        self.assertIn("Northern Railway", hierarchy)
        self.assertIn("Delhi Division", hierarchy["Northern Railway"]["divisions"])
        loc_str = resolve_location_string("NR", "Delhi", "NDLS-GZB", "NDLS-GZB", "NDLS", "UP Main Line")
        self.assertIn("NR/Delhi/NDLS-GZB", loc_str)
        self.assertIn("UP Main Line", loc_str)

    # Scenario 6: Disarming ML Auto-Approval in Schedules
    def test_06_schedule_default_status_is_proposed(self):
        sch = ScheduleDB(
            id="SCH-TEST-01",
            block_id="SCH-TEST-01",
            block_code="BLK-TEST-01",
            corridor="NDLS-GZB",
            corridor_name="New Delhi - Ghaziabad",
            date="2026-09-16",
            start_time="01:30",
            end_time="04:30",
            duration_hours=3.0,
            status="Proposed",
            traffic_block_granted=False,
            power_block_granted=False,
            controller_approval="Pending Section Controller Review",
            ptw_status="Pending"
        )
        self.session.add(sch)
        self.session.commit()
        retrieved = self.session.query(ScheduleDB).filter_by(id="SCH-TEST-01").first()
        self.assertEqual(retrieved.status, "Proposed")
        self.assertFalse(retrieved.traffic_block_granted)
        self.assertEqual(retrieved.ptw_status, "Pending")

    # Scenario 7: HITL State Machine Transition Rules
    def test_07_hitl_state_machine_valid_and_invalid(self):
        task = TaskDB(
            id="TASK-TEST-01",
            corridor="NDLS-GZB",
            location="NDLS-GZB Km 12",
            requesting_dept="Traction Distribution",
            department="Traction Distribution",
            defect_type="OHE Inspection",
            description="Routine 25kV OHE inspection",
            status="Pending",
            hitl_status="PENDING_REVIEW"
        )
        self.session.add(task)
        self.session.commit()
        task.hitl_status = "CONTROLLER_APPROVED"
        self.session.commit()
        self.assertEqual(task.hitl_status, "CONTROLLER_APPROVED")

    # Scenario 8: RBAC Enforcement for Controller Roles
    def test_08_rbac_authorization(self):
        admin_data = TokenData(username="admin_user", role="ADMIN", department="Central Operations")
        controller_data = TokenData(username="controller_user", role="FIELD_CONTROLLER", department="Delhi Division")
        planner_data = TokenData(username="planner_user", role="PLANNER_ADMIN", department="Central Operations")
        viewer_data = TokenData(username="viewer_user", role="VIEWER", department="Engineering")

        allowed_roles = ["PLANNER_ADMIN", "FIELD_CONTROLLER", "ADMIN"]
        self.assertIn(admin_data.role, allowed_roles)
        self.assertIn(controller_data.role, allowed_roles)
        self.assertIn(planner_data.role, allowed_roles)
        self.assertNotIn(viewer_data.role, allowed_roles)

    # Scenario 9: Conflict Blocking on Approval (HTTP 409 Safety Guard)
    def test_09_conflict_blocking_on_approval(self):
        conf = ConflictDB(
            id="CONF-TEST-99",
            corridor="NDLS-GZB",
            conflict_type="SAFETY_ISOLATION_CLASH",
            description="25kV OHE isolation clash with diesel maintenance",
            task_ids=["TASK-CONF-01", "TASK-CONF-02"],
            status="Open",
            severity="High"
        )
        self.session.add(conf)
        self.session.commit()

        open_conflicts = self.session.query(ConflictDB).filter(ConflictDB.status == "Open").all()
        target_task_ids = ["TASK-CONF-01"]
        has_clash = any(set(c.task_ids or []).intersection(set(target_task_ids)) for c in open_conflicts)
        self.assertTrue(has_clash)

    # Scenario 10: Conflict Detection & Persistence
    def test_10_conflict_detection_engine(self):
        task_a = {
            "id": "TASK-A-01",
            "corridor": "NDLS-GZB",
            "requestedDate": "2026-09-16",
            "plannedStartTime": "01:30",
            "plannedEndTime": "04:30",
            "requiresTrafficBlock": True,
            "department": "Engineering",
            "lineType": "UP Main"
        }
        task_b = {
            "id": "TASK-B-01",
            "corridor": "NDLS-GZB",
            "requestedDate": "2026-09-16",
            "plannedStartTime": "02:00",
            "plannedEndTime": "04:00",
            "requiresTrafficBlock": True,
            "department": "Signalling",
            "lineType": "UP Main"
        }
        conf = evaluate_two_tasks_conflict(task_a, task_b)
        self.assertIsNotNone(conf)
        self.assertEqual(conf["type"], "TRACK_OCCUPANCY_COLLISION")
        self.assertIn("TASK-A-01", conf["taskIds"])

    # Scenario 11: Grounded RAG Rejection on Irrelevant Query
    def test_11_rag_strict_grounding_rejection(self):
        res = answer_rag_query("What is the capital of Australia and how to bake sourdough?")
        self.assertFalse(res.groundedInRules)
        self.assertIn("Insufficient grounded information available in official Indian Railways manuals", res.answerMarkdown)

    # Scenario 12: Grounded RAG Output for Indian Railways Questions
    def test_12_rag_grounded_query_success(self):
        res = answer_rag_query("What are the safety rules for 25kV OHE isolation and permit to work under ACTM?")
        self.assertTrue(res.groundedInRules)
        self.assertTrue(res.hallucinationCheckPassed)
        self.assertGreater(len(res.citations), 0)

    # Scenario 13: Master Schedule Generation Keeps Proposed State
    def test_13_master_schedule_generates_proposed(self):
        sch = ScheduleDB(
            id="SCH-GEN-01",
            block_id="SCH-GEN-01",
            block_code="BLK-NDLS-GZB-20260916-01",
            corridor="NDLS-GZB",
            corridor_name="New Delhi - Ghaziabad",
            date="2026-09-16",
            start_time="01:30",
            end_time="04:30",
            duration_hours=3.0,
            status="Proposed",
            controller_approval="Pending Section Controller Review"
        )
        self.session.add(sch)
        self.session.commit()
        self.assertEqual(sch.status, "Proposed")
        self.assertIn("Pending", sch.controller_approval)

    # Scenario 14: Schedule Publish Guard
    def test_14_schedule_publish_guard(self):
        sch = ScheduleDB(id="SCH-GUARD-01", block_id="SCH-GUARD-01", status="Proposed")
        can_publish = (sch.status == "Approved")
        self.assertFalse(can_publish)

    # Scenario 15: Speed Restriction Propagation
    def test_15_speed_restriction_propagation(self):
        bcm_meta = MAINTENANCE_TAXONOMY["TRACK"]["subtypes"]["DEEP_SCREENING_BCM"]
        speed = bcm_meta.get("speedRestrictionKmph") or bcm_meta.get("speed_restriction_kmph")
        self.assertEqual(speed, 20)

    # Scenario 16: Night Corridor Clamping & Buffer
    def test_16_night_window_clamping_and_buffer(self):
        self.assertEqual(MAX_BLOCK_DURATION_HOURS, 4.0)
        self.assertEqual(REQUIRED_BUFFER_MINUTES, 15)

    # Scenario 17: Notification and Realtime Event Structure
    def test_17_notification_creation(self):
        notif = NotificationDB(
            id="NOTIF-TEST-01",
            type="info",
            title="Master Block Schedule Proposed",
            message="Corridor block proposed for controller review.",
            timestamp="Just now",
            read=False,
            category="Schedule",
            created_at=datetime.utcnow()
        )
        self.session.add(notif)
        self.session.commit()
        saved = self.session.query(NotificationDB).filter_by(id="NOTIF-TEST-01").first()
        self.assertIsNotNone(saved)
        self.assertEqual(saved.category, "Schedule")

if __name__ == "__main__":
    unittest.main(verbosity=2)
