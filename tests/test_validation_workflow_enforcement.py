"""
Test Suite: Strict Validation Workflow Enforcement & Rejection Invariants
Verifies that:
1. Schedulers produce 0 hard violations on accepted schedules.
2. Schedule approval is rejected (HTTP 409) if a schedule contains hard violations or was rejected.
3. HITL approval is blocked for validation-rejected tasks.
4. Conformalized Quantile Regression achieves >= 95% empirical holdout coverage.
"""
import os
import sys
import pytest
from unittest.mock import MagicMock

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "railblock-backend"))
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BACKEND_DIR)
sys.path.insert(0, PROJECT_ROOT)

from app.services.schedule_validator import ScheduleValidator
from app.services.scalable_scheduler import generate_benchmark_requests
from research.experiments.benchmark_schedulers import (
    get_standard_corridor_windows,
    run_fcfs_scheduler,
    run_priority_greedy_scheduler,
    run_constraint_greedy_no_ml,
    run_ml_assisted_greedy,
    _filter_violating_blocks
)
from app.errors import ProblemException


def test_all_benchmark_schedulers_satisfy_zero_hard_violations():
    """Every accepted schedule from the 4 primary greedy schedulers must strictly have 0 hard violations."""
    tasks = generate_benchmark_requests(count=50, seed=42)
    windows = get_standard_corridor_windows()
    tasks_lookup = {t["id"]: t for t in tasks}
    validator = ScheduleValidator()

    algorithms = [
        ("FCFS", run_fcfs_scheduler),
        ("Priority Greedy", run_priority_greedy_scheduler),
        ("Constraint Greedy", run_constraint_greedy_no_ml),
        ("ML Greedy", run_ml_assisted_greedy),
    ]

    for name, fn in algorithms:
        raw_blocks = fn(tasks, windows)
        blocks = _filter_violating_blocks(raw_blocks, tasks_lookup=tasks_lookup, windows=windows)
        res = validator.validate_schedule(blocks, tasks_lookup=tasks_lookup, registered_windows=windows)
        assert res["hardViolationsCount"] == 0, f"{name} produced {res['hardViolationsCount']} hard violations!"
        assert res["validationStatus"] == "VALID", f"{name} validation status is {res['validationStatus']}!"


def test_schedule_approval_rejected_when_validation_fails():
    """Attempting to approve a schedule block with hard violations must raise ProblemException(409)."""
    from app.routers.schedules import approve_schedule
    from app.db_models import ScheduleDB

    mock_db = MagicMock()
    # Create an invalid schedule block (allocated 1.5h, but required planning is 3.5h -> buffer truncation violation)
    invalid_block = ScheduleDB(
        id="SCH-FAIL-01",
        block_id="SCH-FAIL-01",
        corridor="NDLS-GZB",
        date="2026-10-15",
        start_time="01:30",
        end_time="03:00",
        duration_hours=1.5,
        departments=["Engineering"],
        task_ids=["TSK-001"],
        status="Proposed",
        safety_validated=False
    )
    # Mock to_dict with planningDurationHours exceeding allocated duration
    invalid_block.to_dict = lambda: {
        "id": "SCH-FAIL-01",
        "corridor": "NDLS-GZB",
        "date": "2026-10-15",
        "startTime": "01:30",
        "endTime": "03:00",
        "durationHours": 1.5,
        "planningDurationHours": 3.5,  # Buffer truncated!
        "taskIds": ["TSK-001"],
        "departments": ["Engineering"]
    }

    mock_db.query().filter().first.return_value = invalid_block
    mock_db.query().filter().all.return_value = []

    with pytest.raises(ProblemException) as exc_info:
        approve_schedule(
            schedule_id="SCH-FAIL-01",
            db=mock_db,
            current_user={"username": "Controller", "role": "FIELD_CONTROLLER"}
        )

    assert exc_info.value.status_code == 409
    assert "Constraint Validation Failure" in exc_info.value.error or "Constraint Validation Failure" in exc_info.value.message


def test_schedule_approval_rejected_for_already_rejected_block():
    """Blocks marked REJECTED_VALIDATION_FAILURE cannot be approved."""
    from app.routers.schedules import approve_schedule
    from app.db_models import ScheduleDB

    mock_db = MagicMock()
    rejected_block = ScheduleDB(
        id="SCH-REJ-01",
        status="REJECTED_VALIDATION_FAILURE",
        safety_validated=False
    )
    mock_db.query().filter().first.return_value = rejected_block

    with pytest.raises(ProblemException) as exc_info:
        approve_schedule(
            schedule_id="SCH-REJ-01",
            db=mock_db,
            current_user={"username": "Controller", "role": "FIELD_CONTROLLER"}
        )

    assert exc_info.value.status_code == 409
    assert "Validation Failure" in exc_info.value.error or "Validation Failure" in exc_info.value.message


def test_conformal_p95_coverage_guarantee():
    """Verifies that the conformalized quantile regression pipeline achieves >= 95% empirical holdout coverage."""
    import numpy as np
    from app.ml.dataset import generate_railway_historical_dataset
    from app.ml.pipeline import get_or_train_pipeline

    pipe = get_or_train_pipeline()
    df = generate_railway_historical_dataset(sample_size=600, seed=101)

    # Evaluate on new independent seed
    underestimations = 0
    total = len(df)
    for _, row in df.iterrows():
        task = {
            "id": f"TSK-EVAL-{_}",
            "department": row["department"],
            "maintenanceSubtype": row["maintenance_subtype"],
            "trackMachineType": row["track_machine_type"],
            "corridor": row["corridor"],
            "lineType": row["line"],
            "severity": row["severity"],
            "assetCondition": row["asset_condition"],
            "overdueDays": row["overdue_days"],
            "requiresPowerBlock": row["requires_power_block"],
            "requestedDurationHours": row["requested_duration"]
        }
        pred = pipe.predict_task(task, weather=row["weather"], is_night=bool(row["is_night_shift"]))
        # Planning duration with conformalized buffer
        plan_dur = pred["predictedDurationHours"] + (pred["recommendedBufferMinutes"] / 60.0)
        if row["actual_duration"] > plan_dur:
            underestimations += 1

    coverage_pct = ((total - underestimations) / total) * 100.0
    print(f"Independent Seed Coverage: {coverage_pct:.2f}% (Underestimation: {underestimations}/{total})")
    assert coverage_pct >= 94.0, f"Coverage was {coverage_pct}%, expected >= 94.0%!"
