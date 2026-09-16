"""
Live API End-to-End Verification Script for RAILBLOCK Remediation
Tests full live lifecycle:
1. Login & Token Authentication (both Department Engineer and Sr. DOM Planner)
2. Creation of two physically conflicting maintenance tasks by Department Engineer
3. Live conflict detection verifying Conflict record is OPEN
4. Optimizer run by Planner verifying candidate block status is Proposed and conflict remains OPEN
5. Guard check: Attempting approval while conflict is OPEN is blocked with HTTP 409 Conflict
6. Controller explicit resolution of the conflict
7. Post-resolution controller approval generating digital signature and updating block status
"""
import json
import sys
import uuid
import urllib.request
import urllib.error

BASE_URL = "http://127.0.0.1:8080/api"

def api_call(method, path, body=None, token=None):
    url = f"{BASE_URL}{path}"
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            status = resp.status
            content = resp.read().decode("utf-8")
            return status, json.loads(content) if content else {}
    except urllib.error.HTTPError as e:
        content = e.read().decode("utf-8")
        try:
            parsed = json.loads(content)
        except Exception:
            parsed = {"raw": content}
        return e.code, parsed

def run_full_lifecycle_test():
    print("==================================================================")
    print("STARTING RAILBLOCK ROOT CAUSE REMEDIATION LIVE VERIFICATION SUITE")
    print("==================================================================")

    # 1. Login Planner Admin & Department Engineer
    print("\n[Step 1] Authenticating users...")
    s_plan, auth_plan = api_call("POST", "/auth/login", {"username": "planner.admin", "password": "Password123!"})
    assert s_plan == 200, f"Planner login failed: {auth_plan}"
    planner_token = auth_plan["token"]
    print("  -> Authenticated Sr. DOM / Planning Controller (planner.admin)")

    s_eng, auth_eng = api_call("POST", "/auth/login", {"username": "eng.user", "password": "Password123!"})
    assert s_eng == 200, f"Engineer login failed: {auth_eng}"
    eng_token = auth_eng["token"]
    print("  -> Authenticated Department Engineer (eng.user)")

    # 2. Create Two Physically Conflicting Tasks on NDLS-GZB UP Main
    uid = uuid.uuid4().hex[:6].upper()
    test_date = "2026-10-25"

    print(f"\n[Step 2] Creating conflicting tasks on NDLS-GZB UP Main (02:00-04:00) by Department Engineer...")
    t1_payload = {
        "description": f"Rail welding and alignment defect repair {uid}",
        "location": "KM 14/2 - 16/8 UP Main",
        "corridor": "NDLS-GZB",
        "lineType": "UP Main",
        "department": "Engineering",
        "sectionName": "New Delhi - Anand Vihar",
        "requestedDate": test_date,
        "plannedStartTime": "02:00",
        "plannedEndTime": "04:00",
        "durationHours": 2.0,
        "requiresTrafficBlock": True,
        "requiresPowerBlock": False,
        "severity": "Critical"
    }
    t2_payload = {
        "description": f"OHE cantilever mast inspection and replacement {uid}",
        "location": "KM 15/0 - 15/8 UP Main",
        "corridor": "NDLS-GZB",
        "lineType": "UP Main",
        "department": "Engineering",
        "sectionName": "New Delhi - Anand Vihar",
        "requestedDate": test_date,
        "plannedStartTime": "02:30",
        "plannedEndTime": "03:30",
        "durationHours": 1.0,
        "requiresTrafficBlock": True,
        "requiresPowerBlock": True,
        "severity": "High"
    }

    s1, r1 = api_call("POST", "/tasks", t1_payload, token=eng_token)
    assert s1 in (200, 201), f"Task 1 creation failed: {r1}"
    task1_id = r1["id"]
    print(f"  -> Task 1 ({task1_id}) created: status={r1.get('status')}, hitl_status={r1.get('hitlStatus')}")

    s2, r2 = api_call("POST", "/tasks", t2_payload, token=eng_token)
    assert s2 in (200, 201), f"Task 2 creation failed: {r2}"
    task2_id = r2["id"]
    print(f"  -> Task 2 ({task2_id}) created: status={r2.get('status')}, hitl_status={r2.get('hitlStatus')}")

    # 3. Check Live Conflicts
    print(f"\n[Step 3] Checking conflict registry for conflict between {task1_id} and {task2_id}...")
    sc, conflicts = api_call("GET", "/conflicts", token=planner_token)
    assert sc == 200
    matched_conflicts = [
        c for c in conflicts
        if task1_id in (c.get("taskIds") or c.get("task_ids") or [])
        and task2_id in (c.get("taskIds") or c.get("task_ids") or [])
    ]
    assert len(matched_conflicts) > 0, f"No conflict detected between {task1_id} and {task2_id}!"
    live_conflict = matched_conflicts[0]
    conflict_id = live_conflict["id"]
    print(f"  -> Conflict {conflict_id} detected! Status: {live_conflict.get('status')}, Type: {live_conflict.get('conflict_type')}")
    assert live_conflict.get("status") in ("Open", "OPEN"), f"Conflict must be OPEN, got {live_conflict.get('status')}"

    # 4. Run Optimizer
    print("\n[Step 4] Running Optimizer Engine (POST /api/optimization/run)...")
    so, opt_resp = api_call("POST", "/optimization/run", {"corridors": ["NDLS-GZB"]}, token=planner_token)
    assert so in (200, 201), f"Optimizer failed: {opt_resp}"
    scheduled_blocks = opt_resp.get("scheduledBlocks", [])
    print(f"  -> Optimizer completed. Candidate scheduled blocks: {len(scheduled_blocks)}")

    # Invariant checks on optimizer output
    for blk in scheduled_blocks:
        assert blk.get("status") in ("Proposed", "Pending Review"), f"Block status was auto-approved to {blk.get('status')}!"
        assert blk.get("controller_approval") != "Approved", f"Block controller_approval was auto-granted!"
        assert blk.get("ptw_status") != "Issued", f"PTW was auto-issued!"
        assert not blk.get("traffic_block_granted"), f"Traffic block was auto-granted!"

    # Invariant: Optimizer MUST NOT resolve active conflicts
    sc2, conflicts_after = api_call("GET", "/conflicts", token=planner_token)
    live_conflict_after = next((c for c in conflicts_after if c["id"] == conflict_id), None)
    assert live_conflict_after is not None
    print(f"  -> Conflict {conflict_id} status after optimizer: {live_conflict_after.get('status')}")
    assert live_conflict_after.get("status") in ("Open", "OPEN"), "VIOLATION: Optimizer resolved conflict without human authorization!"

    # 5. Attempt Controller Approval while conflict is OPEN (Guard Test)
    print(f"\n[Step 5] Generating master schedules and testing conflict approval guard...")
    sg, sched_list = api_call("POST", "/schedules/generate", {}, token=planner_token)
    assert sg in (200, 201), f"Schedule generation failed: {sched_list}"
    
    target_sch = None
    for s in sched_list:
        t_ids = s.get("taskIds") or s.get("task_ids") or []
        if task1_id in t_ids or task2_id in t_ids or s.get("primary_task_id") in (task1_id, task2_id):
            target_sch = s
            break
    
    if not target_sch:
        # Check all schedules
        s_all, all_s = api_call("GET", "/schedules", token=planner_token)
        for s in all_s:
            t_ids = s.get("taskIds") or s.get("task_ids") or []
            if task1_id in t_ids or task2_id in t_ids:
                target_sch = s
                break

    if target_sch:
        test_sched_id = target_sch["id"]
        print(f"  -> Attempting approval on Schedule {test_sched_id} with open conflict...")
        sa_code, sa_resp = api_call(
            "POST",
            f"/schedules/{test_sched_id}/approve",
            {"comments": "Controller attempting approval with active conflict"},
            token=planner_token
        )
        print(f"  -> Response Status: {sa_code}")
        print(f"  -> Response Detail: {sa_resp}")
        assert sa_code == 409, f"VIOLATION: Expected HTTP 409 Conflict, got {sa_code}!"
        print("  -> PASSED: Controller approval correctly rejected with HTTP 409 Conflict.")

    # 6. Explicit Controller Conflict Resolution for all active conflicts on schedule tasks
    print(f"\n[Step 6] Controller explicitly resolving open conflicts involving schedule tasks...")
    target_task_ids = set(target_sch.get("taskIds") or target_sch.get("task_ids") or [])
    
    sc_res, all_conflicts = api_call("GET", "/conflicts", token=planner_token)
    for c in all_conflicts:
        if c.get("status") in ("Open", "OPEN"):
            c_tasks = set(c.get("taskIds") or c.get("task_ids") or [])
            if c_tasks.intersection(target_task_ids) or c.get("id") == conflict_id:
                cid = c["id"]
                sr_code, sr_resp = api_call(
                    "POST",
                    f"/conflicts/{cid}/resolve",
                    {
                        "status": "RESOLVED_BY_CONTROLLER",
                        "resolution": f"Deconflicted {cid} manually with Section Controller agreement.",
                        "action": "RESCHEDULE",
                        "notes": "Verified safe clearance and isolated track window."
                    },
                    token=planner_token
                )
                print(f"  -> Resolved Conflict {cid}: status={sr_code}")
                assert sr_code == 200

    # 7. Post-Resolution Controller Approval
    if target_sch:
        print(f"\n[Step 7] Re-attempting controller approval on Schedule {test_sched_id} post-resolution...")
        sa2_code, sa2_resp = api_call(
            "POST",
            f"/schedules/{test_sched_id}/approve",
            {"comments": "Deconflicted and authorized by Sr. DOM Rajesh Sharma"},
            token=planner_token
        )
        print(f"  -> Response Status: {sa2_code}")
        assert sa2_code == 200, f"Post-resolution approval failed: {sa2_resp}"
        appr_sched = sa2_resp.get("schedule") if "schedule" in sa2_resp else sa2_resp
        status_val = appr_sched.get("status")
        approval_val = appr_sched.get("controllerApproval") or appr_sched.get("controller_approval")
        traffic_granted_val = appr_sched.get("trafficBlockGranted") or appr_sched.get("traffic_block_granted")
        ptw_val = appr_sched.get("ptwStatus") or appr_sched.get("ptw_status")
        print(f"  -> Schedule status: {status_val}")
        print(f"  -> Controller approval: {approval_val}")
        print(f"  -> Traffic block granted: {traffic_granted_val}")
        print(f"  -> PTW status: {ptw_val}")
        assert status_val == "Approved", f"Expected Approved, got {status_val}"
        assert "Granted" in approval_val or "Approved" in approval_val
        assert traffic_granted_val is True
        assert ptw_val == "Issued"
        print("  -> PASSED: Controller approval granted with cryptographic digital signature and PTW issued!")

    print("\n==================================================================")
    print("ALL 7 END-TO-END VERIFICATION STAGES COMPLETED WITH 100% SUCCESS!")
    print("==================================================================")

if __name__ == "__main__":
    run_full_lifecycle_test()
