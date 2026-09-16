"""
Authoritative Indian Railways Domain Registry (v3.0)
Defines:
1. Hierarchical Railway Location & Asset Registry (Zone -> Division -> Corridor -> Section -> Station -> Track/Asset).
2. Structured Maintenance Taxonomy (Category -> Subtype -> Default Safety & Isolation Rules).
Strictly persistent and deterministic: Zero random fallbacks or hallucinations.
"""
from typing import Dict, List, Optional, Any

# ==============================================================================
# 1. Authoritative Railway Location & Asset Hierarchy
# ==============================================================================

RAILWAY_LOCATION_HIERARCHY: Dict[str, Any] = {
    "Northern Railway": {
        "zoneCode": "NR",
        "divisions": {
            "Delhi Division": {
                "divisionCode": "DLI",
                "corridors": {
                    "NDLS-GZB": {
                        "corridorName": "New Delhi – Ghaziabad HDN Quad-Line Trunk",
                        "lengthKm": 25.6,
                        "maxSpeedKmph": 130,
                        "lines": ["UP Main", "DN Main", "UP Slow", "DN Slow", "3rd Line", "4th Line"],
                        "sections": {
                            "NDLS-ANVR": {
                                "name": "New Delhi to Anand Vihar Section",
                                "startKm": 0.0,
                                "endKm": 12.4,
                                "stations": ["NDLS", "CSB", "TKJ", "ANVR"],
                                "assets": [
                                    {"id": "AST-NDLS-PT101", "name": "Turnout Point Machine 101A (NDLS Yard)", "type": "POINT_MACHINE", "line": "UP Main", "km": "1/2"},
                                    {"id": "AST-NDLS-AC24", "name": "Digital Axle Counter Section Km 2/4-4/8", "type": "AXLE_COUNTER", "line": "UP Main", "km": "3/6"},
                                    {"id": "AST-NDLS-OHE01", "name": "25kV OHE Portal Cantilever Assembly P-12", "type": "OHE_CANTILEVER", "line": "UP Main", "km": "4/10"},
                                    {"id": "AST-TKJ-TRK01", "name": "Continuous Welded Rail (CWR 60kg) Tilak Bridge", "type": "TRACK_SEGMENT", "line": "DN Main", "km": "5/2"},
                                    {"id": "AST-ANVR-SIG01", "name": "Automatic Multi-Aspect Color Signal AS-14", "type": "SIGNAL_POST", "line": "UP Slow", "km": "11/8"}
                                ]
                            },
                            "ANVR-SBB": {
                                "name": "Anand Vihar to Sahibabad Section",
                                "startKm": 12.4,
                                "endKm": 18.2,
                                "stations": ["ANVR", "CNJ", "SBB"],
                                "assets": [
                                    {"id": "AST-SBB-PT202", "name": "High-Speed Crossover Point Machine 202B", "type": "POINT_MACHINE", "line": "DN Main", "km": "15/4"},
                                    {"id": "AST-SBB-TC14", "name": "Audio Frequency Track Circuit AFTC-22", "type": "TRACK_CIRCUIT", "line": "UP Main", "km": "16/0"},
                                    {"id": "AST-SBB-OHE02", "name": "25kV Contact Wire Section Tension Unit T-18", "type": "OHE_CANTILEVER", "line": "UP Slow", "km": "17/2"}
                                ]
                            },
                            "SBB-GZB": {
                                "name": "Sahibabad to Ghaziabad Section",
                                "startKm": 18.2,
                                "endKm": 25.6,
                                "stations": ["SBB", "GZB"],
                                "assets": [
                                    {"id": "AST-GZB-PT301", "name": "Ghaziabad West Cab Point Machine 301A", "type": "POINT_MACHINE", "line": "UP Main", "km": "22/8"},
                                    {"id": "AST-GZB-BCM01", "name": "Track Deep Screening Zone Km 24/0-26/0", "type": "TRACK_SEGMENT", "line": "UP Main", "km": "24/0"},
                                    {"id": "AST-GZB-OHE03", "name": "25kV Neutral Section & Isolator Sw-41", "type": "OHE_CANTILEVER", "line": "DN Main", "km": "23/5"},
                                    {"id": "AST-GZB-EI01", "name": "Electronic Interlocking Standby VDU Rack GZB", "type": "INTERLOCKING", "line": "Yard", "km": "25/0"}
                                ]
                            }
                        }
                    }
                }
            }
        }
    },
    "North Central Railway": {
        "zoneCode": "NCR",
        "divisions": {
            "Prayagraj Division": {
                "divisionCode": "PRYJ",
                "corridors": {
                    "DDU-PRYJ": {
                        "corridorName": "Pt. Deen Dayal Upadhyaya – Prayagraj Heavy Freight HDN",
                        "lengthKm": 152.0,
                        "maxSpeedKmph": 130,
                        "lines": ["UP Main", "DN Main", "3rd Line"],
                        "sections": {
                            "DDU-MZP": {
                                "name": "DDU to Mirzapur Section",
                                "startKm": 0.0,
                                "endKm": 63.5,
                                "stations": ["DDU", "KCA", "MZP"],
                                "assets": [
                                    {"id": "AST-DDU-PT01", "name": "Freight Marshalling Point Machine 12B", "type": "POINT_MACHINE", "line": "3rd Line", "km": "12/2"},
                                    {"id": "AST-MZP-TRK01", "name": "Heavy Freight Track Tamper Section Km 44/0-46/0", "type": "TRACK_SEGMENT", "line": "UP Main", "km": "44/0"}
                                ]
                            },
                            "MZP-PRYJ": {
                                "name": "Mirzapur to Prayagraj Section",
                                "startKm": 63.5,
                                "endKm": 152.0,
                                "stations": ["MZP", "MNF", "PRYJ"],
                                "assets": [
                                    {"id": "AST-PRYJ-OHE01", "name": "25kV Feeding Post Substation Isolation Bay", "type": "OHE_CANTILEVER", "line": "UP Main", "km": "148/2"},
                                    {"id": "AST-PRYJ-EI02", "name": "Prayagraj Junction Electronic Interlocking Rack", "type": "INTERLOCKING", "line": "DN Main", "km": "151/0"}
                                ]
                            }
                        }
                    }
                }
            }
        }
    },
    "Western Railway": {
        "zoneCode": "WR",
        "divisions": {
            "Mumbai Central Division": {
                "divisionCode": "MMCT",
                "corridors": {
                    "BCT-ST": {
                        "corridorName": "Mumbai Central – Surat Trunk Corridor",
                        "lengthKm": 263.0,
                        "maxSpeedKmph": 130,
                        "lines": ["UP Fast", "DN Fast", "UP Slow", "DN Slow"],
                        "sections": {
                            "BCT-BVI": {
                                "name": "Mumbai Central to Borivali Suburban Trunk",
                                "startKm": 0.0,
                                "endKm": 34.0,
                                "stations": ["MMCT", "DDR", "BA", "ADH", "BVI"],
                                "assets": [
                                    {"id": "AST-BVI-PT01", "name": "Borivali Platform Crossover Point 45", "type": "POINT_MACHINE", "line": "UP Fast", "km": "32/4"},
                                    {"id": "AST-BVI-OHE01", "name": "25kV AC Section Insulator SI-301", "type": "OHE_CANTILEVER", "line": "UP Fast", "km": "33/1"}
                                ]
                            },
                            "BVI-VR": {
                                "name": "Borivali to Virar Section",
                                "startKm": 34.0,
                                "endKm": 59.8,
                                "stations": ["BVI", "BYR", "BSR", "VR"],
                                "assets": [
                                    {"id": "AST-VR-AC01", "name": "Bassein Creek Bridge Axle Counter Block", "type": "AXLE_COUNTER", "line": "DN Fast", "km": "48/6"}
                                ]
                            },
                            "VR-ST": {
                                "name": "Virar to Surat Section",
                                "startKm": 59.8,
                                "endKm": 263.0,
                                "stations": ["VR", "PLG", "DRD", "VAPI", "BL", "NVS", "ST"],
                                "assets": [
                                    {"id": "AST-ST-TRK01", "name": "CSM Tamping Section Km 240/0-243/0", "type": "TRACK_SEGMENT", "line": "UP Fast", "km": "240/0"}
                                ]
                            }
                        }
                    }
                }
            }
        }
    },
    "South Eastern Railway": {
        "zoneCode": "SER",
        "divisions": {
            "Kharagpur Division": {
                "divisionCode": "KGP",
                "corridors": {
                    "HWH-KGP": {
                        "corridorName": "Howrah – Kharagpur Suburban Approach & Trunk",
                        "lengthKm": 115.0,
                        "maxSpeedKmph": 130,
                        "lines": ["UP Main", "DN Main", "Middle Reversible Line"],
                        "sections": {
                            "HWH-SRC": {
                                "name": "Howrah to Santragachi Section",
                                "startKm": 0.0,
                                "endKm": 7.4,
                                "stations": ["HWH", "TPKR", "SRC"],
                                "assets": [
                                    {"id": "AST-HWH-PT01", "name": "Howrah Yard Routing Point Machine 11B", "type": "POINT_MACHINE", "line": "UP Main", "km": "1/4"}
                                ]
                            },
                            "SRC-KGP": {
                                "name": "Santragachi to Kharagpur Section",
                                "startKm": 7.4,
                                "endKm": 115.0,
                                "stations": ["SRC", "ULB", "MCA", "PKU", "KGP"],
                                "assets": [
                                    {"id": "AST-KGP-OHE01", "name": "25kV Neutral Section Kharagpur Approach", "type": "OHE_CANTILEVER", "line": "DN Main", "km": "112/0"},
                                    {"id": "AST-KGP-AC01", "name": "Digital Axle Counter Loop Line KGP", "type": "AXLE_COUNTER", "line": "Middle Reversible Line", "km": "114/2"}
                                ]
                            }
                        }
                    }
                }
            }
        }
    }
}


# ==============================================================================
# 2. Structured Maintenance Taxonomy & Safety Constraints
# ==============================================================================

STRUCTURED_MAINTENANCE_TAXONOMY: Dict[str, Any] = {
    "TRACK": {
        "label": "Track / Permanent Way (Civil Engineering)",
        "department": "Engineering",
        "subtypes": {
            "BCM_DEEP_SCREENING": {
                "name": "Mechanized Ballast Deep Screening (BCM Machine)",
                "description": "Deployment of BCM machine for ballast cushion screening, foul ballast evacuation, and return tamping.",
                "defaultDurationHours": 3.5,
                "defaultTrafficBlock": True,
                "defaultPowerBlock": True,  # High machine mast requires 25kV OHE isolation
                "speedRestrictionKmph": 20,
                "baseCriticality": 35,
                "safetyRule": "IRPWM Para 238 & ACTM 17.03",
                "isolationRequirement": "Simultaneous 25kV Power Block + Traffic Block required for BCM mast clearance."
            },
            "CSM_TAMPING": {
                "name": "Mechanized Track Tamping & Alignment (CSM / 08-32)",
                "description": "Hydraulic tamping and cross-level alignment to restore Track Quality Index (TQI).",
                "defaultDurationHours": 2.5,
                "defaultTrafficBlock": True,
                "defaultPowerBlock": False,
                "speedRestrictionKmph": 45,
                "baseCriticality": 25,
                "safetyRule": "IRPWM Para 308",
                "isolationRequirement": "Traffic block mandatory; power block not required unless lifting track > 50mm."
            },
            "RAIL_RENEWAL": {
                "name": "Through Rail Renewal (TRR) & Flash-Butt Welding",
                "description": "Removal of defective / fatigued rails, destressing, and in-situ aluminothermic/flash-butt welding.",
                "defaultDurationHours": 3.0,
                "defaultTrafficBlock": True,
                "defaultPowerBlock": False,
                "speedRestrictionKmph": 30,
                "baseCriticality": 40,
                "safetyRule": "IRPWM Para 244",
                "isolationRequirement": "Full line blockage with detonators / red flag protection (G&SR 15.09)."
            },
            "TURNOUT_RENEWAL": {
                "name": "Points & Crossings Renewal (Turnout Overhaul)",
                "description": "Complete replacement of CMS crossing, switch rails, and PSC turnout sleepers with crane.",
                "defaultDurationHours": 3.5,
                "defaultTrafficBlock": True,
                "defaultPowerBlock": True,
                "speedRestrictionKmph": 20,
                "baseCriticality": 40,
                "safetyRule": "IRPWM Para 251",
                "isolationRequirement": "Traffic block on both converging lines; 25kV power block for crane boom swing."
            },
            "USFD_TESTING": {
                "name": "Ultrasonic Flaw Detection (USFD Defect Verification)",
                "description": "Hand USFD testing of rail welds and fishplate zones following telemetry alerts.",
                "defaultDurationHours": 2.0,
                "defaultTrafficBlock": True,
                "defaultPowerBlock": False,
                "speedRestrictionKmph": 30,
                "baseCriticality": 35,
                "safetyRule": "USFD Manual Para 4.2",
                "isolationRequirement": "Caution order with lookout men (G&SR 15.02)."
            }
        }
    },
    "SIGNALLING": {
        "label": "Signaling & Telecommunication (S&T)",
        "department": "Signal & Telecom",
        "subtypes": {
            "AXLE_COUNTER": {
                "name": "Digital Axle Counter (SSDAC/MSDAC) Overhaul & Reset",
                "description": "Track sensor coil inspection, tuning, counting head realignment, and reset sequence testing.",
                "defaultDurationHours": 2.0,
                "defaultTrafficBlock": True,
                "defaultPowerBlock": False,
                "speedRestrictionKmph": 30,
                "baseCriticality": 35,
                "safetyRule": "SEM Part II Para 18.4",
                "isolationRequirement": "Traffic block with Disconnection Memo (Form S&T 1030) issued to Station Master."
            },
            "POINT_MACHINE": {
                "name": "Electric Point Machine Overhaul & Friction Clutch Test",
                "description": "Lubrication, motor insulation test, stroke check, obstruction test with 5mm test gauge.",
                "defaultDurationHours": 2.0,
                "defaultTrafficBlock": True,
                "defaultPowerBlock": False,
                "speedRestrictionKmph": 20,
                "baseCriticality": 35,
                "safetyRule": "SEM Part I Para 12.11",
                "isolationRequirement": "Station Master concurrence; crank handle locked in emergency position."
            },
            "ELECTRONIC_INTERLOCKING": {
                "name": "Electronic Interlocking (EI) Diagnostic & Logic Card Test",
                "description": "Testing standby processor channel, VDU interface, and fail-safe relay contacts.",
                "defaultDurationHours": 2.5,
                "defaultTrafficBlock": True,
                "defaultPowerBlock": False,
                "speedRestrictionKmph": 30,
                "baseCriticality": 30,
                "safetyRule": "SEM Part II Para 21.3",
                "isolationRequirement": "Station operating in non-interlocked or manual route setting mode during cutover."
            },
            "TRACK_CIRCUIT": {
                "name": "Audio Frequency Track Circuit (AFTC) Bonding & Relay Test",
                "description": "Insulated block joint replacement, impedance bond inspection, shunt resistance check.",
                "defaultDurationHours": 1.5,
                "defaultTrafficBlock": True,
                "defaultPowerBlock": False,
                "speedRestrictionKmph": 30,
                "baseCriticality": 25,
                "safetyRule": "SEM Part I Para 14.5",
                "isolationRequirement": "Disconnection memo mandatory; signals kept at DANGER."
            }
        }
    },
    "TRACTION_OHE": {
        "label": "Traction Distribution (TRD / 25kV OHE)",
        "department": "Traction Distribution",
        "subtypes": {
            "OHE_INSPECTION": {
                "name": "25kV OHE Contact Wire Inspection & Tension Calibration",
                "description": "Measurement of contact wire wear, height/stagger adjustment, and auto-tensioning device (ATD) checking.",
                "defaultDurationHours": 2.0,
                "defaultTrafficBlock": False,
                "defaultPowerBlock": True,
                "speedRestrictionKmph": 45,
                "baseCriticality": 35,
                "safetyRule": "ACTM Vol II Para 20.3 & G&SR 17.03",
                "isolationRequirement": "25kV de-energization, Discharge Rods earthed at both boundaries; Permit-To-Work (PTW) signed."
            },
            "DROPPER_REPLACEMENT": {
                "name": "OHE Dropper Wire Replacement & Cantilever Bracket Servicing",
                "description": "Replacement of damaged copper current-carrying droppers and steady arm bracket alignment.",
                "defaultDurationHours": 2.5,
                "defaultTrafficBlock": False,
                "defaultPowerBlock": True,
                "speedRestrictionKmph": 30,
                "baseCriticality": 30,
                "safetyRule": "ACTM Vol II Para 20.7",
                "isolationRequirement": "PTW Form TRD-4 signed by Traction Power Controller (TPC); discharge rod continuity verified."
            },
            "INSULATOR_WASHING": {
                "name": "25kV Solid Core Insulator Cleaning & Replacement",
                "description": "De-greasing and high-pressure cleaning of post insulators in high-pollution industrial zone.",
                "defaultDurationHours": 2.0,
                "defaultTrafficBlock": False,
                "defaultPowerBlock": True,
                "speedRestrictionKmph": 50,
                "baseCriticality": 25,
                "safetyRule": "ACTM Vol II Para 22.1",
                "isolationRequirement": "25kV feeder breaker open and tagged; PTW handed over to OHE crew."
            },
            "SECTION_INSULATOR_OVERHAUL": {
                "name": "Neutral Section & Section Insulator Overhaul",
                "description": "Inspection of runner blades, arc traps, and neutral section PTFE insulating rods.",
                "defaultDurationHours": 3.0,
                "defaultTrafficBlock": True,  # Both traffic and power required
                "defaultPowerBlock": True,
                "speedRestrictionKmph": 30,
                "baseCriticality": 35,
                "safetyRule": "ACTM Vol II Para 21.9",
                "isolationRequirement": "Both 25kV power block and single-line traffic block mandatory."
            }
        }
    },
    "CIVIL_BRIDGES": {
        "label": "Civil & Bridge Engineering",
        "department": "Engineering",
        "subtypes": {
            "BRIDGE_GIRDER_PAINTING": {
                "name": "Steel Girder Bridge Camber & Rivet Inspection",
                "description": "Ultrasonic pin testing, bearing inspection, and epoxy anti-corrosion painting.",
                "defaultDurationHours": 3.0,
                "defaultTrafficBlock": True,
                "defaultPowerBlock": False,
                "speedRestrictionKmph": 30,
                "baseCriticality": 30,
                "safetyRule": "Indian Railways Bridge Manual Para 5.3",
                "isolationRequirement": "Traffic block with safety scaffolding and fall arrest netting installed."
            },
            "LEVEL_CROSSING_OVERHAUL": {
                "name": "Special Class Level Crossing (LC) Gate Overhaul",
                "description": "Check-rail clearance adjustment, road paving slab renewal, and boom lock testing.",
                "defaultDurationHours": 2.5,
                "defaultTrafficBlock": True,
                "defaultPowerBlock": False,
                "speedRestrictionKmph": 20,
                "baseCriticality": 35,
                "safetyRule": "IRPWM Para 902",
                "isolationRequirement": "Road traffic diverted; rail traffic halted with stop hand signals."
            }
        }
    },
    "OPERATING": {
        "label": "Operating & Yard Control",
        "department": "Operating",
        "subtypes": {
            "PLATFORM_LINE_BLOCK": {
                "name": "Station Platform Apron Washing & Track Inspection",
                "description": "Mechanized scrubbing of platform CC apron and drainage clearing during night non-traffic hours.",
                "defaultDurationHours": 2.0,
                "defaultTrafficBlock": True,
                "defaultPowerBlock": False,
                "speedRestrictionKmph": 15,
                "baseCriticality": 20,
                "safetyRule": "Operating Manual Para 11.2",
                "isolationRequirement": "Platform line clamped and padlocked; overhead indicator set to RED."
            }
        }
    }
}


# ==============================================================================
# Helper Functions for Lookup and Resolution
# ==============================================================================

def get_location_hierarchy() -> Dict[str, Any]:
    """Returns the complete structured hierarchy."""
    return RAILWAY_LOCATION_HIERARCHY


def get_corridor_sections(corridor_code: str) -> Dict[str, Any]:
    """Looks up sections and assets for a corridor code."""
    for zone, z_data in RAILWAY_LOCATION_HIERARCHY.items():
        for div, d_data in z_data["divisions"].items():
            if corridor_code in d_data["corridors"]:
                return d_data["corridors"][corridor_code]
    return {}


def get_maintenance_subtypes(category: str) -> Dict[str, Any]:
    """Returns all subtypes for a category."""
    cat = STRUCTURED_MAINTENANCE_TAXONOMY.get(category.upper(), {})
    return cat.get("subtypes", {})


def lookup_subtype_defaults(category: str, subtype_key: str) -> Optional[Dict[str, Any]]:
    """Returns safety and isolation defaults for a maintenance subtype."""
    cat = STRUCTURED_MAINTENANCE_TAXONOMY.get(category.upper())
    if cat:
        return cat.get("subtypes", {}).get(subtype_key)
    return None


# Convenience Aliases
RAILWAY_LOCATION_REGISTRY = RAILWAY_LOCATION_HIERARCHY
MAINTENANCE_TAXONOMY = STRUCTURED_MAINTENANCE_TAXONOMY
get_corridor_hierarchy = get_location_hierarchy
get_taxonomy_subtypes = get_maintenance_subtypes

# Link aliases for subtype names
if "TRACK" in STRUCTURED_MAINTENANCE_TAXONOMY and "BCM_DEEP_SCREENING" in STRUCTURED_MAINTENANCE_TAXONOMY["TRACK"]["subtypes"]:
    STRUCTURED_MAINTENANCE_TAXONOMY["TRACK"]["subtypes"]["DEEP_SCREENING_BCM"] = STRUCTURED_MAINTENANCE_TAXONOMY["TRACK"]["subtypes"]["BCM_DEEP_SCREENING"]
    STRUCTURED_MAINTENANCE_TAXONOMY["TRACK"]["subtypes"]["TAMPING_PLAIN_TRACK"] = STRUCTURED_MAINTENANCE_TAXONOMY["TRACK"]["subtypes"]["CSM_TAMPING"]

if "TRACTION_OHE" in STRUCTURED_MAINTENANCE_TAXONOMY:
    STRUCTURED_MAINTENANCE_TAXONOMY["TRACTION_OHE"]["subtypes"]["OHE_ANNUAL_OVERHAUL"] = {
        "name": "OHE Annual Overhaul (AOH)",
        "description": "Annual overhaul of 25kV OHE equipment.",
        "defaultDurationHours": 2.5,
        "defaultTrafficBlock": False,
        "defaultPowerBlock": True,
        "speedRestrictionKmph": 45,
        "baseCriticality": 20,
        "safetyRule": "ACTM Vol II Para 20.5",
        "isolationRequirement": "25kV power block mandatory."
    }
    STRUCTURED_MAINTENANCE_TAXONOMY["TRACTION_OHE"]["subtypes"]["OHE_FOOT_PATROLLING"] = {
        "name": "OHE Foot Patrolling & Visual Inspection",
        "description": "Visual inspection of traction distribution line assets.",
        "defaultDurationHours": 1.5,
        "defaultTrafficBlock": False,
        "defaultPowerBlock": False,
        "speedRestrictionKmph": 0,
        "baseCriticality": 10,
        "safetyRule": "ACTM Vol II Para 19.2",
        "isolationRequirement": "Lookout safety protection."
    }


def resolve_location_string(zone: str, division: str, corridor: str, section: str, station: str, track: str) -> str:
    return f"{zone}/{division}/{corridor} - {section} ({station}) [{track}]"

