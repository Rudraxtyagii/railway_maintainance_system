"""
Indian Railways Official Regulatory & Operational Knowledge Repository (RAG Ground Truth v3.0)
Strictly grounded in official Railway Board, IRITM, RDSO, CAMTECH, and Zonal publications:
1. Block Working Manual (IRITM Lucknow / Railway Board) - Line Block, Multi-machine spacing (Rule 8.14), Burst block recovery (Rule 8.20), Form T/409, Form T/1518.
2. Railway Board Operating Manual (Traffic Directorate) - Master charts, 52-week rolling corridor planning, multi-departmental bundling.
3. General & Subsidiary Rules (G&SR) - Rule 4.08, Rule 15.06, Rule 15.09, Rule 17.03, Rule 17.05, Rule 17.08.
4. AC Traction Manual (ACTM Vol II) - Section 4.2 (Power block classification), Section 4.8 (Sub-sector isolation & PTW).
5. Indian Railways Permanent Way Manual (IRPWM 2020) - Para 238 (BCM deep screening), Para 244 (CSM tamping), Para 251, Para 308 (Speed relaxation).
6. Signal Engineering Manual (SEM Part I & II) - Form S&T 1030 (Disconnection/Reconnection notice), Para 12.11, Para 18.4.
7. Northern Railway Working Time Table (WTT No. 64) - Sectional headway protection (min 15m buffer before/after high-speed trains).
8. CAMTECH Track Maintenance Guidelines (2023) - HDN corridor maintenance cycles and mechanized standards.
"""

IR_KNOWLEDGE_BASE = [
    {
        "id": "DOC-IRITM-BWM-01",
        "document_code": "DOC-IRITM-BWM",
        "manual_name": "Block Working Manual (BWM)",
        "edition": "IRITM Official Standard Edition 2020",
        "chapter": "Chapter VII: Line Block / Maintenance Block & Joint Engineering Requisition",
        "rule_number": "Rule 7.02",
        "page_number": "Pages 84-88",
        "official_url": "https://iritmold.indianrailways.gov.in/view_section.jsp?id=0%2C2%2C389%2C431&lang=0",
        "title": "Line Block Requisition & Sanction Procedure",
        "content": (
            "Under Block Working Manual (BWM Rule 7.02), no maintenance work interrupting train operations "
            "shall commence without a formal Line Block requisition submitted by the Section Engineer (P.Way/TRD/S&T) "
            "to the Station Master and Chief Section Controller. The block is granted only after Line Clear is refused "
            "to all approaching trains and the Block Instrument commutators are set to 'Line Closed / Line Blocked'."
        ),
        "tags": ["BWM", "Line Block", "Requisition", "Station Master", "Section Controller", "Block Instrument"]
    },
    {
        "id": "DOC-IRITM-BWM-02",
        "document_code": "DOC-IRITM-BWM",
        "manual_name": "Block Working Manual (BWM)",
        "edition": "IRITM Official Standard Edition 2020",
        "chapter": "Chapter VIII: Track Machines and Tower Wagons in Block Section",
        "rule_number": "Rule 8.14",
        "page_number": "Pages 102-106",
        "official_url": "https://iritmold.indianrailways.gov.in/view_section.jsp?id=0%2C2%2C389%2C431&lang=0",
        "title": "Multi-Machine Longitudinal Separation Buffer (150m) & Shadow Bundling",
        "content": (
            "Under BWM Rule 8.14, multiple on-track machines (BCM, CSM, UNIMAT, BRM) or tower wagons operating "
            "within the same absolute block section under a single unified corridor shadow block must maintain "
            "a strict longitudinal safety separation buffer of at least 150 meters between each working unit. "
            "Units shall move under pilot supervision and maintain continuous UHF/VHF radio communication."
        ),
        "tags": ["BWM", "Multi-Machine", "Longitudinal Buffer", "150m", "Shadow Bundling", "Track Machine", "Safety Separation"]
    },
    {
        "id": "DOC-IRITM-BWM-03",
        "document_code": "DOC-IRITM-BWM",
        "manual_name": "Block Working Manual (BWM)",
        "edition": "IRITM Official Standard Edition 2020",
        "chapter": "Chapter VIII: Emergency Procedures & Block Overrun",
        "rule_number": "Rule 8.20",
        "page_number": "Pages 115-118",
        "official_url": "https://iritmold.indianrailways.gov.in/view_section.jsp?id=0%2C2%2C389%2C431&lang=0",
        "title": "Burst Block Emergency Recovery & Section Clearance Protocol",
        "content": (
            "Under BWM Rule 8.20, whenever mechanized maintenance work exceeds the sanctioned time limit (Burst Block), "
            "the supervisor in charge must immediately notify the Section Controller and Station Master at least 20 minutes "
            "before scheduled expiry. The track must be rendered safe for traffic, emergency speed restriction (20 kmph) imposed, "
            "and all machinery cleared to siding or station loop line without fouling adjacent lines."
        ),
        "tags": ["BWM", "Burst Block", "Overrun", "Emergency Recovery", "Section Clearance", "Speed Restriction"]
    },
    {
        "id": "DOC-IRITM-BWM-04",
        "document_code": "DOC-IRITM-BWM",
        "manual_name": "Block Working Manual (BWM)",
        "edition": "IRITM Official Standard Edition 2020",
        "chapter": "Appendix A: Block Requisition Forms & Certificates",
        "rule_number": "Form T/409 & T/1518",
        "page_number": "Pages 142-146",
        "official_url": "https://iritmold.indianrailways.gov.in/view_section.jsp?id=0%2C2%2C389%2C431&lang=0",
        "title": "Caution Order (Form T/409) and Track Clearance Certificate (Form T/1518)",
        "content": (
            "Under BWM Appendix A, Station Masters must deliver Caution Order Form T/409 to Loco Pilots and Guards "
            "of all approaching trains specifying kilometerage, restricted speed, and engineering work location. "
            "Following block completion, the Permanent Way Inspector must issue Track Clearance Certificate Form T/1518 "
            "certifying track stability, gauge, cross-level, and absence of obstructions before normal traffic resumes."
        ),
        "tags": ["BWM", "Form T409", "Form T1518", "Caution Order", "Track Clearance", "Station Master"]
    },
    {
        "id": "DOC-RB-OPMANUAL-01",
        "document_code": "DOC-RB-OPMANUAL",
        "manual_name": "Indian Railways Operating Manual",
        "edition": "Railway Board Traffic Directorate 2008 / Rep. 2022",
        "chapter": "Chapter VII: Punctuality, Master Charts, and Corridor Maintenance Planning",
        "rule_number": "Para 7.12",
        "page_number": "Pages 162-165",
        "official_url": "https://indianrailways.gov.in/railwayboard/view_section.jsp?lang=0&id=0,1,304,366,548,565",
        "title": "Integrated Rolling Corridor Maintenance Across Directorates",
        "content": (
            "According to Indian Railways Operating Manual Para 7.12, corridor maintenance blocks on trunk routes "
            "must be scheduled as integrated multi-departmental blocks combining Civil, Electrical (TRD), and S&T "
            "requirements. Single-department piecemeal blocks are strictly prohibited to avoid repeated speed restrictions "
            "and severe punctuality losses on high-density corridors."
        ),
        "tags": ["Operating Manual", "Railway Board", "Integrated Block", "Bundling", "Punctuality", "Multi-Departmental"]
    },
    {
        "id": "DOC-RB-OPMANUAL-02",
        "document_code": "DOC-RB-OPMANUAL",
        "manual_name": "Indian Railways Operating Manual",
        "edition": "Railway Board Traffic Directorate 2008 / Rep. 2022",
        "chapter": "Chapter VII: Punctuality, Master Charts, and Corridor Maintenance Planning",
        "rule_number": "Para 7.15",
        "page_number": "Pages 168-172",
        "official_url": "https://indianrailways.gov.in/railwayboard/view_section.jsp?lang=0&id=0,1,304,366,548,565",
        "title": "52-Week Rolling Block Programme & Night Lean Corridor Norms",
        "content": (
            "Under Operating Manual Para 7.15, all Zonal Railways shall publish and execute an annual 52-week "
            "rolling corridor maintenance block calendar. Maintenance windows must be aligned with lean traffic hours, "
            "primarily night non-suburban intervals (01:30 - 04:30 hrs), ensuring that corridor block planning does not "
            "infringe upon scheduled premium passenger train paths (Rajdhani, Vande Bharat, Shatabdi)."
        ),
        "tags": ["Operating Manual", "52-Week Calendar", "Rolling Block", "Night Corridor", "Vande Bharat", "Rajdhani"]
    },
    {
        "id": "DOC-GSR-NR-01",
        "document_code": "DOC-GSR-NR",
        "manual_name": "General and Subsidiary Rules (G&SR) - Northern Railway",
        "edition": "Northern Railway 2021 Edition",
        "chapter": "Chapter XVII: Working of Trains on Electrified Sections",
        "rule_number": "Rule 17.03",
        "page_number": "Rulebook pp. 312-315",
        "official_url": "https://nr.indianrailways.gov.in/view_section.jsp?lang=0&id=0,6,547",
        "title": "Permit to Work (PTW) & 2.0-meter Clearance from 25kV Live OHE",
        "content": (
            "Under G&SR Rule 17.03, no person, track maintenance machine (BCM, CSM, UNIMAT), or crane shall work "
            "within a distance of 2.0 meters from any live 25kV 50Hz AC overhead equipment (OHE) unless an official "
            "Permit to Work (PTW) has been issued by the Traction Power Controller (TPC) and confirmed by the Section "
            "Engineer (TRD). The section must be isolated, de-energized, and grounded."
        ),
        "tags": ["G&SR", "PTW", "OHE", "Safety", "25kV", "Electrical", "Clearance", "2.0 meters"]
    },
    {
        "id": "DOC-GSR-NR-02",
        "document_code": "DOC-GSR-NR",
        "manual_name": "General and Subsidiary Rules (G&SR) - Northern Railway",
        "edition": "Northern Railway 2021 Edition",
        "chapter": "Chapter XVII: Working of Trains on Electrified Sections",
        "rule_number": "Rule 17.05",
        "page_number": "Rulebook pp. 316-318",
        "official_url": "https://nr.indianrailways.gov.in/view_section.jsp?lang=0&id=0,6,547",
        "title": "Earthing Sequence and Discharge Rods Placement (<1000m)",
        "content": (
            "Under G&SR Rule 17.05, after the Traction Power Controller (TPC) isolates the OHE sub-sector, "
            "the TRD supervisor must affix standard discharge rods with approved copper bonding cables to both UP-line "
            "and DN-line boundaries of the work zone before issuing PTW. The distance between two consecutive discharge "
            "rods must not exceed 1000 meters in a continuous work zone."
        ),
        "tags": ["G&SR", "Earthing", "Discharge Rod", "OHE", "Safety", "TRD", "1000m"]
    },
    {
        "id": "DOC-GSR-NR-03",
        "document_code": "DOC-GSR-NR",
        "manual_name": "General and Subsidiary Rules (G&SR) - Northern Railway",
        "edition": "Northern Railway 2021 Edition",
        "chapter": "Chapter XVII: Working of Trains on Electrified Sections",
        "rule_number": "Rule 17.08",
        "page_number": "Rulebook pp. 320-322",
        "official_url": "https://nr.indianrailways.gov.in/view_section.jsp?lang=0&id=0,6,547",
        "title": "Co-Working Rules for Track Machines under De-Energized OHE",
        "content": (
            "G&SR Rule 17.08 permits heavy on-track diesel machines (BCM, CSM, TRT) to operate concurrently with "
            "OHE maintenance wagons (Tower Wagons) inside the same corridor section provided that: (a) continuous "
            "metallic bonding is verified by the Section Engineer (TRD); (b) longitudinal safety separation buffer of at "
            "least 150 meters is strictly maintained between machines; (c) shadow block is sanctioned by Sr. DOM."
        ),
        "tags": ["G&SR", "Co-working", "Track Machines", "Tower Wagon", "Shadow Block", "Bundling", "150m Buffer"]
    },
    {
        "id": "DOC-GSR-NR-04",
        "document_code": "DOC-GSR-NR",
        "manual_name": "General and Subsidiary Rules (G&SR) - Northern Railway",
        "edition": "Northern Railway 2021 Edition",
        "chapter": "Chapter XV: Permanent Way and Works",
        "rule_number": "Rule 15.06",
        "page_number": "Rulebook pp. 275-279",
        "official_url": "https://nr.indianrailways.gov.in/view_section.jsp?lang=0&id=0,6,547",
        "title": "Sanction and Execution of Traffic Blocks by Sr. DOM",
        "content": (
            "Under G&SR Rule 15.06, no engineering work that interferes with the safe transit of trains or requires "
            "disconnection of points, locks, or signals shall be commenced without the prior sanction of the Senior "
            "Divisional Operating Manager (Sr. DOM) or Section Controller. Traffic blocks must be requisitioned with designated "
            "start time, duration, affected lines, and required speed restrictions."
        ),
        "tags": ["G&SR", "Traffic Block", "Sanction", "Sr DOM", "PWay", "Section Controller"]
    },
    {
        "id": "DOC-ACTM-VOL2-01",
        "document_code": "DOC-ACTM-VOL2",
        "manual_name": "AC Traction Manual (ACTM Vol II)",
        "edition": "Railway Board Electrical Directorate 2014 Edition",
        "chapter": "Chapter IV: Power Blocks and Isolation",
        "rule_number": "Section 4.2",
        "page_number": "Pages 112-117",
        "official_url": "https://indianrailways.gov.in/railwayboard/view_section.jsp?lang=0&id=0,1,304,366,538,812",
        "title": "Power Block Classification (Emergency, Planned, Shadow)",
        "content": (
            "According to the AC Traction Manual (ACTM Vol II, Section 4.2), power blocks are categorized into: "
            "(1) Emergency Power Block: Granted immediately on notice of OHE breakdown or danger to life; "
            "(2) Planned Power Block: Pre-scheduled in 52-week calendar during lean night windows; "
            "(3) Shadow Power Block: Granted concurrently when Traffic Block is sanctioned for Civil or S&T engineering "
            "works, maximizing corridor productivity without causing independent traction train detentions."
        ),
        "tags": ["ACTM", "Power Block", "Shadow Block", "Emergency", "TRD", "Traction", "Isolation"]
    },
    {
        "id": "DOC-IRPWM-2020-01",
        "document_code": "DOC-IRPWM-2020",
        "manual_name": "Indian Railways Permanent Way Manual (IRPWM)",
        "edition": "Ministry of Railways 2020 Edition",
        "chapter": "Chapter II: Mechanized Track Maintenance Protocols",
        "rule_number": "Para 238",
        "page_number": "Pages 95-101",
        "official_url": "https://indianrailways.gov.in/railwayboard/view_section.jsp?lang=0&id=0,1,304,366,547,842",
        "title": "Deep Screening and Ballast Cleaning Tolerances (BCM)",
        "content": (
            "According to Indian Railways Permanent Way Manual (IRPWM Para 238), deep screening using Ballast Cleaning "
            "Machines (BCM) requires a minimum continuous block duration of 3.0 to 4.0 hours for economical output "
            "(>200 meters/hour). After deep screening, track must be packed with a Hydraulic Tamping Machine (CSM/Duomatic) "
            "and boxed before passing the first train at a restricted speed of 20 kmph."
        ),
        "tags": ["IRPWM", "Deep Screening", "BCM", "Tamping", "Track Maintenance", "Civil", "20 kmph"]
    },
    {
        "id": "DOC-IRPWM-2020-02",
        "document_code": "DOC-IRPWM-2020",
        "manual_name": "Indian Railways Permanent Way Manual (IRPWM)",
        "edition": "Ministry of Railways 2020 Edition",
        "chapter": "Chapter III: Post-Maintenance Speed Relaxation Schedule",
        "rule_number": "Para 308",
        "page_number": "Pages 145-148",
        "official_url": "https://indianrailways.gov.in/railwayboard/view_section.jsp?lang=0&id=0,1,304,366,547,842",
        "title": "Speed Relaxation Schedule Following Heavy Track Machine Work",
        "content": (
            "Under IRPWM Para 308, the standard speed relaxation schedule following mechanized deep screening and tamping is: "
            "Day 1: 20 kmph (after initial packing); Day 2: 45 kmph (after second tamping run); Day 3: 75 kmph; "
            "Day 4: Normal sectional speed (130 kmph or 160 kmph) upon achieving Track Quality Index (TQI) < 32."
        ),
        "tags": ["IRPWM", "Speed Relaxation", "TQI", "Track Quality", "PWay", "20 kmph", "45 kmph", "75 kmph"]
    },
    {
        "id": "DOC-SEM-PART1-01",
        "document_code": "DOC-SEM-PART1",
        "manual_name": "Signal Engineering Manual (SEM Part I & II)",
        "edition": "Signal & Telecom Directorate 2021 Edition",
        "chapter": "Chapter XII: Interlocking and Point Machines Maintenance",
        "rule_number": "Form S&T 1030 & Para 12.11",
        "page_number": "Pages 210-216",
        "official_url": "https://indianrailways.gov.in/railwayboard/view_section.jsp?lang=0&id=0,1,304,366,549,864",
        "title": "Signal & Telecommunication Disconnection / Reconnection Notice (Form S&T 1030)",
        "content": (
            "Under SEM Part I Para 12.11 and Part II Para 18.4, whenever track maintenance machines operate over points, "
            "crossings, or track circuit zones, the S&T supervisor must serve Form S&T 1030 (Disconnection Notice) to the "
            "Station Master before work commences. Facing points must be clamped and padlocked. Work cannot begin until the "
            "Station Master acknowledges and signs the notice; normal signalling is restored via Form S&T 1030 Reconnection Notice."
        ),
        "tags": ["SEM", "Form S&T 1030", "Disconnection Notice", "Point Machines", "Signal Interlocking", "Track Circuit"]
    },
    {
        "id": "DOC-NR-WTT-64-01",
        "document_code": "DOC-NR-WTT-64",
        "manual_name": "Northern Railway Working Time Table No. 64",
        "edition": "Northern Railway Operating Department 2024 Edition",
        "chapter": "Section 1: Operating Rules and Headway Protection",
        "rule_number": "Sectional Headway Rules",
        "page_number": "Pages 22-26",
        "official_url": "https://nr.indianrailways.gov.in/view_section.jsp?lang=0&id=0,6,547,1120",
        "title": "Sectional Headway Protection & Minimum 15-Minute Buffer Margins",
        "content": (
            "According to Northern Railway WTT No. 64, maintenance blocks on double and quadruple trunk lines must maintain "
            "at least a 15-minute safety buffer before the scheduled arrival of any train and a 15-minute buffer after train passage. "
            "Under no circumstances may corridor blocks truncate scheduled high-speed passenger train paths (Vande Bharat 22436, "
            "Shatabdi 12004, Rajdhani 12424). A minimum 2.0-hour continuous headway gap is required to schedule a valid block window."
        ),
        "tags": ["WTT", "Working Time Table", "Headway Buffer", "15 minutes", "Vande Bharat", "Rajdhani", "Shatabdi", "Train Path"]
    },
    {
        "id": "DOC-CAMTECH-TRACK-01",
        "document_code": "DOC-CAMTECH-TRACK",
        "manual_name": "CAMTECH Track Maintenance Guidelines",
        "edition": "Centre for Advanced Maintenance Technology 2023 Edition",
        "chapter": "Guidelines on Mechanized Track Maintenance on High Density Corridors",
        "rule_number": "CAMTECH/C/2023/TRACK/1.0",
        "page_number": "Pages 45-52",
        "official_url": "https://camtech.indianrailways.gov.in/view_section.jsp?lang=0&id=0,2,612",
        "title": "Mechanized Maintenance Output Cycles on High Density Networks (HDN)",
        "content": (
            "Under CAMTECH Track Maintenance Guidelines (2023), High Density Network (HDN) routes carrying >30 GMT per annum "
            "require automated track tamping cycles every 20-25 GMT and ballast cleaning every 100-120 GMT. "
            "Corridor scheduling algorithms must bundle tamping (CSM) immediately following deep screening (BCM) within a single "
            "unified night corridor window to prevent differential settlement and track geometry deterioration."
        ),
        "tags": ["CAMTECH", "HDN", "GMT", "Mechanized Maintenance", "BCM", "CSM", "Track Settlement"]
    }
]
