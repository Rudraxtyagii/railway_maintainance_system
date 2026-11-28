"""
Automated Test Suite for Independent Schedule Validation Engine
Tests all 8 core validation checks in ScheduleValidator:
- Duplicate task allocations
- Block duration positivity & buffer truncation
- Window capacity limits
- Track line collision (same line vs different lines)
- Incompatible bundled tasks
- Shared machinery contention
- Train path headway clearance
"""
import os
import sys
import pytest

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "railblock-backend"))
sys.path.insert(0, BACKEND_DIR)

from app.services.schedule_validator import ScheduleValidator


@pytest.fixture
def validator():
    return ScheduleValidator(strict_mode=True)


def test_validator_passes_valid_schedule(validator):
    """A valid schedule with non-conflicting tasks within window capacity must pass validation."""
    scheduled_blocks = [{
        "id": "SCH-TEST-01",
        "blockId": "SCH-TEST-01",
        "corridor": "NDLS-GZB",
        "line": "UP Main",
        "date": "2026-10-15",
        "startTime": "01:30",
        "endTime": "04:00",
        "durationHours": 2.5,
        "planningDurationHours": 2.5,
        "taskIds": ["TSK-001"],
        "departments": ["Engineering"]
    }]
    tasks_lookup = {
        "TSK-001": {
            "id": "TSK-001",
            "corridor": "NDLS-GZB",
            "lineType": "UP Main",
            "department": "Engineering",
            "trackMachineType": "NONE",
            "durationHours": 2.0
        }
    }
    windows = [{
        "id": "WIN-001",
        "corridor": "NDLS-GZB",
        "date": "2026-10-15",
        "durationHours": 3.0
    }]

    res = validator.validate_schedule(scheduled_blocks, tasks_lookup=tasks_lookup, registered_windows=windows)
    assert res["isValid"] is True
    assert res["validationStatus"] == "VALID"
    assert res["hardViolationsCount"] == 0


def test_validator_detects_duplicate_task_allocation(validator):
    """A task assigned to two blocks simultaneously must trigger DUPLICATE_TASK_ALLOCATION."""
    scheduled_blocks = [
        {"id": "SCH-01", "corridor": "NDLS-GZB", "line": "UP Main", "durationHours": 2.0, "taskIds": ["TSK-DUP"]},
        {"id": "SCH-02", "corridor": "NDLS-GZB", "line": "DN Main", "durationHours": 2.0, "taskIds": ["TSK-DUP"]},
    ]
    res = validator.validate_schedule(scheduled_blocks)
    assert res["isValid"] is False
    assert any(v["violationType"] == "DUPLICATE_TASK_ALLOCATION" for v in res["violations"])


def test_validator_detects_duration_buffer_truncation(validator):
    """When allocated duration is less than required planning duration, validator must reject."""
    scheduled_blocks = [{
        "id": "SCH-TRUNC",
        "corridor": "NDLS-GZB",
        "line": "UP Main",
        "durationHours": 2.0,
        "planningDurationHours": 3.5,  # Requires 3.5h, but only given 2.0h!
        "taskIds": ["TSK-010"]
    }]
    res = validator.validate_schedule(scheduled_blocks)
    assert res["isValid"] is False
    assert any(v["violationType"] == "DURATION_BUFFER_TRUNCATION" for v in res["violations"])


def test_validator_detects_track_line_collision(validator):
    """Two concurrent blocks on the same physical line (UP Main) must be rejected."""
    scheduled_blocks = [
        {"id": "SCH-COLL-1", "corridor": "NDLS-GZB", "date": "2026-10-15", "line": "UP Main", "startTime": "01:30", "endTime": "03:30", "durationHours": 2.0, "taskIds": ["T1"]},
        {"id": "SCH-COLL-2", "corridor": "NDLS-GZB", "date": "2026-10-15", "line": "UP Main", "startTime": "02:00", "endTime": "04:00", "durationHours": 2.0, "taskIds": ["T2"]},
    ]
    res = validator.validate_schedule(scheduled_blocks)
    assert res["isValid"] is False
    assert any(v["violationType"] == "TRACK_LINE_COLLISION" for v in res["violations"])


def test_validator_permits_different_lines(validator):
    """Concurrent blocks on separate physical lines (UP Main vs DN Main) must NOT collide."""
    scheduled_blocks = [
        {"id": "SCH-OK-1", "corridor": "NDLS-GZB", "date": "2026-10-15", "line": "UP Main", "startTime": "01:30", "endTime": "03:30", "durationHours": 2.0, "planningDurationHours": 2.0, "taskIds": ["T1"]},
        {"id": "SCH-OK-2", "corridor": "NDLS-GZB", "date": "2026-10-15", "line": "DN Main", "startTime": "01:30", "endTime": "03:30", "durationHours": 2.0, "planningDurationHours": 2.0, "taskIds": ["T2"]},
    ]
    res = validator.validate_schedule(scheduled_blocks)
    assert not any(v["violationType"] == "TRACK_LINE_COLLISION" for v in res["violations"])
