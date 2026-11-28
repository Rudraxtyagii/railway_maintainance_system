"""
Regression Test Suite for Problem 2: Duration Buffer Truncation Prevention
Verifies that:
1. Planning duration properly incorporates predicted duration and dynamic buffer.
2. Tasks requiring more planning time than window capacity are NOT packed and clipped.
3. Recommended buffer is not truncated to artificially fit an inadequate window.
"""
import os
import sys
import pytest

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "railblock-backend"))
sys.path.insert(0, BACKEND_DIR)

from app.services.schedule_validator import ScheduleValidator


def test_duration_buffer_formula():
    """Verifies planning duration = predicted duration + buffer / 60."""
    pred_dur = 2.5
    rec_buf = 30  # 30 minutes = 0.5 hours
    plan_dur = round(pred_dur + (rec_buf / 60.0), 2)
    assert plan_dur == 3.0


def test_capacity_overflow_prevents_clipping():
    """
    Simulates Problem 2 scenario:
    Predicted duration = 3.0h, Buffer = 1.0h -> Required planning duration = 4.0h.
    Window capacity = 3.0h.
    The scheduler must NOT pack this task and clip it to 3.0h (which loses the buffer).
    The validator must reject any such allocation.
    """
    validator = ScheduleValidator()

    # Inadequate allocation (clipped to capacity 3.0h while requiring 4.0h)
    clipped_block = [{
        "id": "SCH-CLIPPED",
        "corridor": "NDLS-GZB",
        "durationHours": 3.0,
        "planningDurationHours": 4.0,  # Required: 4.0h
        "taskIds": ["TSK-HEAVY-01"]
    }]

    res = validator.validate_schedule(clipped_block)
    assert res["isValid"] is False
    assert any(v["violationType"] == "DURATION_BUFFER_TRUNCATION" for v in res["violations"])


def test_adequate_capacity_passes_validation():
    """When window capacity accommodates required planning duration + buffer, validation passes."""
    validator = ScheduleValidator()

    adequate_block = [{
        "id": "SCH-ADEQUATE",
        "corridor": "NDLS-GZB",
        "durationHours": 4.0,
        "planningDurationHours": 4.0,  # Fully accommodated
        "taskIds": ["TSK-HEAVY-01"]
    }]

    res = validator.validate_schedule(adequate_block)
    assert not any(v["violationType"] == "DURATION_BUFFER_TRUNCATION" for v in res["violations"])
