import os
import sys
import unittest
from datetime import datetime
import uuid

# Set in-memory sqlite test database
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["SECRET_KEY"] = "test_remediation_secret_2026"
os.environ["JWT_SECRET"] = "test_remediation_secret_2026"

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.exceptions import HTTPException

from app.database import Base
from app.db_models import (
    TaskDB, ScheduleDB, ConflictDB, CorridorDB, CorridorWindowDB,
    NotificationDB, AuditLogDB, BundleDB, OptimizationRunDB, UserDB
)
from app.routers.tasks import create_task
from app.routers.optimization import run_optimization
from app.routers.schedules import generate_master_schedule, approve_schedule
from app.routers.conflicts import resolve_conflict
from app.routers.hitl import submit_hitl_review_decision
from app.routers.ml_optimization import predict_task_ml
from app.models import (
    TaskCreate, OptimizationRequest, ConflictResolveRequest,
    HITLReviewActionRequest
)
from app.errors import ProblemException


class RailblockRemediationIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = create_engine("sqlite:///:memory:", echo=False)
        Base.metadata.create_all(cls.engine)
        cls.Session = sessionmaker(bind=cls.engine)

        # Seed corridor for foreign key constraints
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
        # Clean up tables between test runs
        self.session.query(AuditLogDB).delete()
        self.session.query(NotificationDB).delete()
        self.session.query(OptimizationRunDB).delete()
        self.session.query(ScheduleDB).delete()
        self.session.query(BundleDB).delete()
        self.session.query(ConflictDB).delete()
        self.session.query(TaskDB).delete()
        self.session.query(CorridorWindowDB).delete()
        self.session.commit()
        self.session.close()

    # =========================================================================
    # Scenario 1: Two Conflicting Requests Created (Requirements 7 & 16)
    # =========================================================================
    def test_01_two_conflicting_requests_initial_state(self):
        """
        Create Request A and B on same corridor, same line, same time window.
        Expected: A & B are PENDING_REVIEW; ConflictDB status is Open.
        """
        user_eng = {"id": "USR-02", "username": "engineer.ndls", "role": "DEPT_ENGINEER", "department": "Engineering", "name": "Anita Verma"}

        req_a = TaskCreate(
            corridor="NDLS-GZB",
            lineType="UP Main",
            location="KM 14/2 - 16/8",
            department="Engineering",
            description="Deep Screening BCM Work",
            defectType="Track Geometry / Ballast Deficiency",
            maintenanceType="TRACK",
            maintenanceSubtype="DEEP_SCREENING_BCM",
            plannedStartTime="01:30",
            plannedEndTime="04:30",
            requestedDate="2026-09-20",
            durationHours=3.0,
            requiresTrafficBlock=True
        )
        t_a = create_task(req_a, db=self.session, current_user=user_eng)

        req_b = TaskCreate(
            corridor="NDLS-GZB",
            lineType="UP Main",
            location="KM 15/0 - 15/6",
            department="Signal & Telecom",
            description="Interlocking Point Machine Renewal",
            defectType="Point Machine Failure",
            maintenanceType="SIGNALLING",
            maintenanceSubtype="POINT_MACHINE",
            plannedStartTime="01:30",
            plannedEndTime="04:30",
            requestedDate="2026-09-20",
            durationHours=3.0,
            requiresTrafficBlock=True
        )
        t_b = create_task(req_b, db=self.session, current_user=user_eng)

        # Verify DB directly
        db_a = self.session.query(TaskDB).filter(TaskDB.id == t_a["id"]).first()
        db_b = self.session.query(TaskDB).filter(TaskDB.id == t_b["id"]).first()
        self.assertIsNotNone(db_a)
        self.assertIsNotNone(db_b)
        self.assertEqual(db_a.hitl_status, "PENDING_REVIEW")
        self.assertEqual(db_b.hitl_status, "PENDING_REVIEW")
        self.assertTrue(db_a.has_conflicts)
        self.assertTrue(db_b.has_conflicts)

        conflicts = self.session.query(ConflictDB).filter(ConflictDB.status.in_(["Open", "OPEN"])).all()
        self.assertEqual(len(conflicts), 1)
        conf = conflicts[0]
        self.assertIn(conf.status, ["Open", "OPEN"])
        self.assertIn(db_a.id, conf.task_ids)
        self.assertIn(db_b.id, conf.task_ids)
        self.assertEqual(conf.conflict_type, "TRACK_OCCUPANCY_COLLISION")

    # =========================================================================
    # Scenario 2: Optimizer Execution on Conflicting Tasks (Requirements 1, 2, 7)
    # =========================================================================
    def test_02_optimizer_does_not_approve_or_resolve_conflicts(self):
        """
        Run optimizer on the two conflicting tasks.
        Expected:
        - ConflictDB status remains OPEN.
        - NO bundle created grouping A and B.
        - Schedule is Proposed, NOT Approved.
        - trafficBlockGranted is False, powerBlockGranted is False, ptwStatus is Pending.
        - Tasks remain Proposed / PENDING_REVIEW.
        """
        # Create tasks A and B
        user_eng = {"id": "USR-02", "username": "engineer.ndls", "role": "DEPT_ENGINEER", "department": "Engineering", "name": "Anita Verma"}
        req_a = TaskCreate(
            corridor="NDLS-GZB", lineType="UP Main", location="KM 14/2", department="Engineering",
            description="Deep Screening BCM", defectType="Track Geometry", maintenanceType="TRACK",
            plannedStartTime="01:30", plannedEndTime="04:30", requestedDate="2026-09-20", durationHours=3.0,
            requiresTrafficBlock=True
        )
        t_a = create_task(req_a, db=self.session, current_user=user_eng)

        req_b = TaskCreate(
            corridor="NDLS-GZB", lineType="UP Main", location="KM 14/8", department="Signal & Telecom",
            description="Point Machine Renewal", defectType="Point Machine", maintenanceType="SIGNALLING",
            plannedStartTime="01:30", plannedEndTime="04:30", requestedDate="2026-09-20", durationHours=3.0,
            requiresTrafficBlock=True
        )
        t_b = create_task(req_b, db=self.session, current_user=user_eng)

        # Run Optimizer
        opt_req = OptimizationRequest(corridors=["NDLS-GZB"])
        res = run_optimization(opt_req, db=self.session)

        # 1. Verify conflict status in DB is STILL OPEN
        db_conf = self.session.query(ConflictDB).first()
        self.assertIsNotNone(db_conf)
        self.assertIn(db_conf.status, ["Open", "OPEN"])
        self.assertNotEqual(db_conf.status, "Resolved")
        self.assertNotEqual(db_conf.status, "RESOLVED")

        # 2. Verify summary shows 0 conflicts resolved
        self.assertEqual(res["summary"]["conflictsResolved"], 0)

        # 3. Verify no bundle grouped A and B together
        bundles = self.session.query(BundleDB).all()
        for b in bundles:
            grouped = set(b.task_ids or [])
            self.assertFalse(grouped == {t_a["id"], t_b["id"]}, "Hard conflicting tasks must NEVER be bundled together!")

        # 4. Verify all schedules are Proposed and unapproved
        db_schedules = self.session.query(ScheduleDB).all()
        self.assertGreater(len(db_schedules), 0)
        for s in db_schedules:
            self.assertEqual(s.status, "Proposed")
            self.assertFalse(s.traffic_block_granted)
            self.assertFalse(s.power_block_granted)
            self.assertEqual(s.ptw_status, "Pending")
            self.assertIn("Pending", s.controller_approval)

        # 5. Verify tasks remain Proposed / PENDING_REVIEW
        db_a = self.session.query(TaskDB).filter(TaskDB.id == t_a["id"]).first()
        db_b = self.session.query(TaskDB).filter(TaskDB.id == t_b["id"]).first()
        self.assertEqual(db_a.status, "Proposed")
        self.assertEqual(db_b.status, "Proposed")
        self.assertEqual(db_a.hitl_status, "PENDING_REVIEW")
        self.assertEqual(db_b.hitl_status, "PENDING_REVIEW")

    # =========================================================================
    # Scenario 3: Controller Approval Blocked by Hard Conflict (Requirement 8)
    # =========================================================================
    def test_03_controller_approval_blocked_with_http_409(self):
        """
        Attempting controller approval while active conflict exists MUST raise HTTP 409 Conflict.
        Database state must NOT be modified.
        """
        user_eng = {"id": "USR-02", "username": "engineer.ndls", "role": "DEPT_ENGINEER", "department": "Engineering", "name": "Anita Verma"}
        req_a = TaskCreate(
            corridor="NDLS-GZB", lineType="UP Main", location="KM 14/2", department="Engineering",
            description="Deep Screening BCM", defectType="Track Geometry", maintenanceType="TRACK",
            plannedStartTime="01:30", plannedEndTime="04:30", requestedDate="2026-09-20", durationHours=3.0,
            requiresTrafficBlock=True
        )
        t_a = create_task(req_a, db=self.session, current_user=user_eng)

        req_b = TaskCreate(
            corridor="NDLS-GZB", lineType="UP Main", location="KM 14/8", department="Signal & Telecom",
            description="Point Machine Renewal", defectType="Point Machine", maintenanceType="SIGNALLING",
            plannedStartTime="01:30", plannedEndTime="04:30", requestedDate="2026-09-20", durationHours=3.0,
            requiresTrafficBlock=True
        )
        t_b = create_task(req_b, db=self.session, current_user=user_eng)

        controller_user = {"id": "USR-01", "name": "Rajesh Sharma", "role": "FIELD_CONTROLLER", "department": "Section Control"}

        # Attempt to approve Task A via HITL review
        action_req = HITLReviewActionRequest(taskId=t_a["id"], action="APPROVE", remarks="Controller trying to approve clashing task")
        with self.assertRaises(HTTPException) as ctx:
            submit_hitl_review_decision(action_req, db=self.session, current_user=controller_user)

        self.assertEqual(ctx.exception.status_code, 409)
        self.assertIn("HARD CONFLICT DETECTED", ctx.exception.detail)

        # Verify database was NOT changed to approved
        db_a = self.session.query(TaskDB).filter(TaskDB.id == t_a["id"]).first()
        self.assertEqual(db_a.hitl_status, "PENDING_REVIEW")
        self.assertNotEqual(db_a.status, "Approved")

        # Conflict must remain OPEN
        db_conf = self.session.query(ConflictDB).first()
        self.assertIn(db_conf.status, ["Open", "OPEN"])

    # =========================================================================
    # Scenario 4: Human Explicit Conflict Resolution + Approval (Requirement 9)
    # =========================================================================
    def test_04_explicit_human_conflict_resolution_and_subsequent_approval(self):
        """
        Controller explicitly resolves/waives the conflict with reasons.
        Only then does approval succeed, generating digital signature and audit log.
        """
        user_eng = {"id": "USR-02", "username": "engineer.ndls", "role": "DEPT_ENGINEER", "department": "Engineering", "name": "Anita Verma"}
        req_a = TaskCreate(
            corridor="NDLS-GZB", lineType="UP Main", location="KM 14/2", department="Engineering",
            description="Deep Screening BCM", defectType="Track Geometry", maintenanceType="TRACK",
            plannedStartTime="01:30", plannedEndTime="04:30", requestedDate="2026-09-20", durationHours=3.0,
            requiresTrafficBlock=True
        )
        t_a = create_task(req_a, db=self.session, current_user=user_eng)

        req_b = TaskCreate(
            corridor="NDLS-GZB", lineType="UP Main", location="KM 14/8", department="Signal & Telecom",
            description="Point Machine Renewal", defectType="Point Machine", maintenanceType="SIGNALLING",
            plannedStartTime="01:30", plannedEndTime="04:30", requestedDate="2026-09-20", durationHours=3.0,
            requiresTrafficBlock=True
        )
        t_b = create_task(req_b, db=self.session, current_user=user_eng)

        conf = self.session.query(ConflictDB).first()
        self.assertIsNotNone(conf)

        controller_user = {"id": "USR-01", "name": "Rajesh Sharma", "role": "FIELD_CONTROLLER", "department": "Section Control"}

        # Controller explicitly resolves conflict
        resolve_body = ConflictResolveRequest(
            resolution="S&T work rescheduled to adjacent DN track; UP track dedicated to deep screening.",
            status="RESOLVED_BY_CONTROLLER"
        )
        res_conf = resolve_conflict(conf.id, resolve_body, db=self.session, current_user=controller_user)

        self.assertEqual(res_conf["status"], "RESOLVED_BY_CONTROLLER")
        db_conf = self.session.query(ConflictDB).filter(ConflictDB.id == conf.id).first()
        self.assertEqual(db_conf.status, "RESOLVED_BY_CONTROLLER")

        # Verify audit record created for conflict resolution
        audit = self.session.query(AuditLogDB).filter(AuditLogDB.resource_id == conf.id).first()
        self.assertIsNotNone(audit)
        self.assertIn("RESOLVED_BY_CONTROLLER", audit.action)

        # Now controller approves Task A via HITL
        action_req = HITLReviewActionRequest(taskId=t_a["id"], action="APPROVE", remarks="Conflict cleared. Approved.")
        decision = submit_hitl_review_decision(action_req, db=self.session, current_user=controller_user)

        self.assertEqual(decision.status, "CONTROLLER_APPROVED")
        self.assertIn("IR-CRIS-SIG-", decision.digitalSignature)

        # Verify Task in DB is CONTROLLER_APPROVED
        db_a = self.session.query(TaskDB).filter(TaskDB.id == t_a["id"]).first()
        self.assertEqual(db_a.hitl_status, "CONTROLLER_APPROVED")
        self.assertEqual(db_a.status, "Approved")

    # =========================================================================
    # Scenario 5: Non-Conflicting Requests (Requirement 10)
    # =========================================================================
    def test_05_non_conflicting_requests_stay_proposed(self):
        """
        Two requests on non-overlapping intervals (10:00-12:00 vs 12:00-14:00).
        Expected: Zero conflicts detected. Optimizer produces Proposed schedule; remains PENDING_REVIEW.
        """
        user_eng = {"id": "USR-02", "username": "engineer.ndls", "role": "DEPT_ENGINEER", "department": "Engineering", "name": "Anita Verma"}
        req_a = TaskCreate(
            corridor="NDLS-GZB", lineType="UP Main", location="KM 10", department="Engineering",
            description="Morning Track Tamping", defectType="Track Geometry", maintenanceType="TRACK",
            plannedStartTime="10:00", plannedEndTime="12:00", requestedDate="2026-09-20", durationHours=2.0,
            requiresTrafficBlock=True
        )
        t_a = create_task(req_a, db=self.session, current_user=user_eng)

        req_b = TaskCreate(
            corridor="NDLS-GZB", lineType="UP Main", location="KM 10", department="Signal & Telecom",
            description="Afternoon Signal Calibration", defectType="Signal Aspect", maintenanceType="SIGNALLING",
            plannedStartTime="12:00", plannedEndTime="14:00", requestedDate="2026-09-20", durationHours=2.0,
            requiresTrafficBlock=True
        )
        t_b = create_task(req_b, db=self.session, current_user=user_eng)

        conflicts = self.session.query(ConflictDB).all()
        self.assertEqual(len(conflicts), 0, "No conflict should be created for non-overlapping intervals!")

        opt_req = OptimizationRequest(corridors=["NDLS-GZB"])
        res = run_optimization(opt_req, db=self.session)

        # Still Proposed, requiring human controller review
        db_schedules = self.session.query(ScheduleDB).all()
        for s in db_schedules:
            self.assertEqual(s.status, "Proposed")
            self.assertEqual(s.ptw_status, "Pending")

    # =========================================================================
    # Scenario 6: ML Prediction Invariant (Requirement 11)
    # =========================================================================
    def test_06_ml_optimizer_does_not_mutate_governance_state(self):
        """
        ML inference must only calculate duration, risk, and buffers.
        It must never mutate approval status, controller approval, digital signature, PTW, or block grants.
        """
        task_dict = {
            "id": "TASK-ML-01",
            "corridor": "NDLS-GZB",
            "department": "Engineering",
            "severity": "Critical",
            "durationHours": 3.0,
            "overdueDays": 5,
            "requiresPowerBlock": True,
            "requiresTrafficBlock": True,
            "status": "Pending",
            "hitl_status": "PENDING_REVIEW"
        }
        pred = predict_task_ml(task_dict)
        self.assertGreater(pred.predictedDurationHours, 0)
        self.assertGreater(pred.overrunRiskPercent, 0)
        self.assertGreater(pred.recommendedBufferMinutes, 0)

        # Verify task input was NOT mutated
        self.assertEqual(task_dict["status"], "Pending")
        self.assertEqual(task_dict["hitl_status"], "PENDING_REVIEW")
        self.assertNotIn("digital_signature", task_dict)
        self.assertNotIn("controller_approval", task_dict)


if __name__ == "__main__":
    unittest.main(verbosity=2)
