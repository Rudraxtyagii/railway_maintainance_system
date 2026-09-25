"""
Indian Railways Regulatory Rulebook Instruction Dataset for Fine-Tuning LLaMA-3-8B
Formatted strictly in Meta Llama-3 Chat Template format:
  <|begin_of_text|><|start_header_id|>system<|end_header_id|>
  {system_prompt}<|eot_id|>
  <|start_header_id|>user<|end_header_id|>
  {instruction}<|eot_id|>
  <|start_header_id|>assistant<|end_header_id|>
  {reasoning_and_statutory_response}<|eot_id|>
"""
import json
import os
from typing import List, Dict

SYSTEM_PROMPT = (
    "You are RAILBLOCK-LLaMA, an expert Indian Railways Operating Rules AI assistant fine-tuned on "
    "the General & Subsidiary Rules (G&SR 2020), AC Traction Manual (ACTM Vol II), "
    "Indian Railways Permanent Way Manual (IRPWM 2020), Block Working Manual (BWM), and Railway Board "
    "Rolling Block Guidelines. Your mission is to provide rigorous, zero-hallucination, statutory-grounded "
    "explanations and generate official dispatch forms (T/409, T/351, PTW) for Section Controllers."
)

IR_LLAMA3_TRAINING_PAIRS: List[Dict[str, str]] = [
    {
        "instruction": (
            "Explain the regulatory safety prerequisites and Section Controller authority required "
            "before granting a 3-hour deep screening ballast cleaner (BCM) block on the NDLS-GZB UP Main line."
        ),
        "response": (
            "### Statutory Rulebook Analysis (IRPWM 2020 & G&SR)\n\n"
            "**1. Authorizing Authority (G&SR Rule 15.06):**\n"
            "Under Indian Railways General & Subsidiary Rules (G&SR) Rule 15.06, no maintenance work involving "
            "track interference or machine deployment may commence without explicit sanction from the Section Controller. "
            "The Controller must verify that the block section is clear of approaching trains, grant the block on the control "
            "circuit, exchange private numbers with the Station Masters at both block stations, and log the entry in the Train Register.\n\n"
            "**2. Ballast & Machine Safety Protocols (IRPWM Para 808 & 814):**\n"
            "Prior to deploying a continuous Ballast Cleaning Machine (BCM), the Senior Section Engineer (P-Way) must ensure:\n"
            "• Sufficient ballast cushion is available for post-screening track stability.\n"
            "• Initial speed restriction of 30 km/h must be enforced immediately upon commencement of work (IRPWM Para 814).\n"
            "• Dynamic Track Stabilizer (DGS) or heavy tamping machine must follow within 2 hours of screening to restore track consolidation.\n\n"
            "**3. Power Block Integration (ACTM Vol II Para 17.03):**\n"
            "Because the BCM cutter chain operates within 2.0 meters of the 25kV OHE overhead equipment, a simultaneous "
            "Power Block must be taken under ACTM Para 17.03. The OHE must be de-energized, isolated at the nearest switching post, "
            "and discharge rods affixed on both sides before the civil machine enters the work zone.\n\n"
            "**Official Verdict:** Approved with Integrated Traffic + 25kV Power Block. Mandatory Caution Order (Form T/409) at 30 km/h."
        )
    },
    {
        "instruction": (
            "What mandatory procedure must be followed when S&T point machine maintenance requires disconnecting "
            "interlocking at Sahibabad Junction (SBB)?"
        ),
        "response": (
            "### Statutory Rulebook Analysis (Signal Engineering Manual & G&SR Rule 3.51)\n\n"
            "**1. Disconnection Notice (Form S&T (T/351)):**\n"
            "Under G&SR Rule 3.51 and Signal Engineering Manual (SEM) Chapter 3, no signaling gear, point machine, or "
            "track circuit may be disconnected for testing or maintenance without issuing a formal Disconnection Notice "
            "(Form T/351) to the Station Master on duty.\n\n"
            "**2. Station Master Consent & Route Locking:**\n"
            "The Station Master must not accept the T/351 memo until all affected signals are placed to 'ON' (Danger), "
            "point levers/buttons are clamped and padlocked, and the Section Controller has recorded the disconnection.\n\n"
            "**3. Reconnection & Joint Testing:**\n"
            "Upon completion, the S&T Inspector and Station Master must perform joint physical operations of the point machine, "
            "verify correspondence on the visual display unit (VDU), and sign the Reconnection Notice (Part II of T/351) "
            "exchanging private numbers."
        )
    },
    {
        "instruction": (
            "Why is a shadow corridor maintenance bundling recommended between Civil P-Way tamping and OHE cantilever inspection on NDLS-AGC?"
        ),
        "response": (
            "### Rolling Block Programme Guidelines (Railway Board Policy 2024)\n\n"
            "**1. Downtime Minimization & Shadow Bundling Principle:**\n"
            "Under Railway Board Rolling Block Programme Joint Circular (2024), corridor maintenance on High Density "
            "Networks (HDN) must utilize 'Shadow Bundling'. When a primary department (Civil Engineering) requires a 2.5-hour "
            "traffic block for continuous tamping, secondary departments (TRD/OHE and S&T) operating within the same spatial boundaries "
            "must be scheduled concurrently.\n\n"
            "**2. Safety & Operational Synergy:**\n"
            "• Civil Tamping (CSM 08-32) occupies track Km 18/4 - 21/0.\n"
            "• TRD Tower Wagon conducts cantilever inspection and tree trimming within the same protected section.\n"
            "• Net corridor detention is reduced from 2.5 hrs + 2.0 hrs (4.5 hrs total separate) to just 2.5 hrs combined.\n"
            "• Net train downtime saved: 2.0 hours (44.4% operational efficiency gain).\n\n"
            "**3. Regulatory Compliance:**\n"
            "Both departments must coordinate under the supervision of the Section Controller, with independent PTW numbers "
            "issued to each departmental supervisor."
        )
    },
    {
        "instruction": (
            "Explain the fog weather operating restrictions under G&SR Rule 3.61 and why night tamping blocks require extra safety buffers."
        ),
        "response": (
            "### Statutory Rulebook Analysis (G&SR Rule 3.61 & Northern Railway Joint Circular)\n\n"
            "**1. Fog Signal Devices & Reduced Headway (G&SR 3.61):**\n"
            "When visibility is severely impaired by dense fog (visibility distance < 180 meters):\n"
            "• Station Masters must deploy Fog Signalmen with detonating audio-capsules 270m ahead of First Stop Signals.\n"
            "• Maximum permissible speed on Automatic Block sections is restricted to 60 km/h (or 30 km/h in dense fog).\n\n"
            "**2. Dynamic Safety Buffer Allocation:**\n"
            "Because machine sighting distances are shortened and crew mobilization is delayed, the AI scheduling engine "
            "mandates an additional 25-minute buffer between maintenance release and scheduled express train paths.\n"
            "This guarantees that even if machine packing experiences an overrun, trailing passenger trains will not be detained outside outer signals."
        )
    }
]


def export_llama3_jsonl(filepath: str):
    """Exports dataset to jsonl format matching official LLaMA-3 instruction fine-tuning datasets."""
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        for pair in IR_LLAMA3_TRAINING_PAIRS:
            prompt = (
                f"<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\n"
                f"{SYSTEM_PROMPT}<|eot_id|>\n"
                f"<|start_header_id|>user<|end_header_id|>\n\n"
                f"{pair['instruction']}<|eot_id|>\n"
                f"<|start_header_id|>assistant<|end_header_id|>\n\n"
                f"{pair['response']}<|eot_id|>"
            )
            f.write(json.dumps({"text": prompt, "system": SYSTEM_PROMPT, "instruction": pair["instruction"], "output": pair["response"]}, ensure_ascii=False) + "\n")


JSONL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dataset", "llama3_ir_instructions.jsonl")
