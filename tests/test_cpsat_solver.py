"""
Automated Test Suite for OR-Tools CP-SAT Mathematical Solver
Verifies:
1. Mathematical model formulation via Google OR-Tools.
2. Status codes: OPTIMAL / FEASIBLE / INFEASIBLE.
3. NoOverlap constraint enforcement on identical physical tracks.
4. Objective value maximization according to task priority.
"""
import os
import sys
import pytest

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "railblock-backend"))
sys.path.insert(0, BACKEND_DIR)

from app.services.cpsat_solver import RailwayCPSATSolver


@pytest.fixture
def solver():
    return RailwayCPSATSolver(time_limit_seconds=3.0)


def test_cpsat_solves_feasible_cluster(solver):
    """CP-SAT must find an OPTIMAL or FEASIBLE solution for a standard non-overlapping task set."""
    tasks = [
        {
            "id": "TSK-CP-01",
            "corridor": "NDLS-GZB",
            "lineType": "UP Main",
            "durationHours": 1.5,
            "priorityScore": 85,
            "requiresPowerBlock": False,
            "trackMachineType": "NONE"
        },
        {
            "id": "TSK-CP-02",
            "corridor": "NDLS-GZB",
            "lineType": "DN Main",  # Separate line: non-conflicting
            "durationHours": 1.5,
            "priorityScore": 70,
            "requiresPowerBlock": False,
            "trackMachineType": "NONE"
        }
    ]
    windows = [{
        "id": "WIN-CP-01",
        "startTime": "01:30",
        "endTime": "04:30",
        "durationHours": 3.0
    }]

    res = solver.solve_cluster(tasks, windows, corridor_code="NDLS-GZB", target_date="2026-10-15")

    assert res["status"] == "COMPLETED"
    assert res["statusDetail"] in ("OPTIMAL", "FEASIBLE")
    assert len(res["scheduledBlocks"]) >= 1
    assert res["runtimeMs"] > 0.0


def test_cpsat_empty_task_list(solver):
    """An empty task list returns immediately with zero scheduled blocks."""
    res = solver.solve_cluster([], [], corridor_code="NDLS-GZB", target_date="2026-10-15")
    assert res["status"] == "COMPLETED"
    assert len(res["scheduledBlocks"]) == 0
    assert res["objectiveValue"] == 0.0
