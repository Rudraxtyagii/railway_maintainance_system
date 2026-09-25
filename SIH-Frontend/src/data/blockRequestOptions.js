/**
 * Indian Railways Standardized Operational Options for Block Requisitions
 * Eliminates manual typing by providing official CRIS / Railway Board dropdown values.
 */

export const DEPARTMENT_DEFECTS = {
  Engineering: [
    'Track Geometry & Ballast Deficiency (BCM / CSM Deployment)',
    'Turnout Switch & Crossing Renewal (TSR / TWS)',
    'Continuous Track Tamping & Dynamic Stabilization (CSM 08-32 + DGS)',
    'Deep Ballast Screening & Shoulder Cleaning (BCM Plasser)',
    'Ultrasonic Rail Flaw Detection (USFD) & Joint Rectification',
    'Through Sleeper Renewal (TSR) & Fastener Replacement',
    'Rail Grinding & Profile Rectification (RGM 72-Stone)',
    'LWR De-stressing & Neutral Temperature Clamping (tp = 38°C)',
    'Emergency Rail Fracture Clamping / Caution Order (T/409)'
  ],
  'Traction Distribution': [
    '25kV OHE Periodic Inspection & Tower Wagon Patrol',
    'Cantilever Assembly & Dropper Re-adjustment',
    'Neutral Section Overhaul & PTFE Insulator Replacement',
    'OHE Isolator & Section Insulator Contact Testing',
    'Tree Trimming & 2.0m Safe Electrical Clearance',
    'Contact Wire Height & Stagger Rectification',
    'Power Block Feeder Isolation & Earth Rod Testing'
  ],
  'Electrical / Traction': [
    '25kV OHE Periodic Inspection & Tower Wagon Patrol',
    'Cantilever Assembly & Dropper Re-adjustment',
    'Neutral Section Overhaul & PTFE Insulator Replacement',
    'OHE Isolator & Section Insulator Contact Testing',
    'Tree Trimming & 2.0m Safe Electrical Clearance',
    'Contact Wire Height & Stagger Rectification'
  ],
  'Signal & Telecom': [
    'Point Machine Motor Overhaul & Detection Contact Alignment',
    'Solid State Interlocking (SSI/EI) Card Diagnostics & Testing',
    'Multi-Section Digital Axle Counter (MSDAC) Sensor Calibration',
    'Track Circuit Insulation Joint Renewal & Bonding Test',
    'Signal Aspect LED Unit Replacement & Overlap Alignment',
    'Armoured Signalling Cable Trenching & Jointing',
    'Interlocking Disconnection Memo Testing (Form T/351)'
  ],
  Operating: [
    'Station Yard Turnout Overhaul & Marshaling Siding Shunt',
    'Level Crossing Gate Mechanism & Flange-way Clearance',
    'Joint Safety Inspection & Emergency Caution Order Verification'
  ]
};

export const CORRIDOR_LOCATIONS = {
  'NDLS-GZB': [
    'Km 02/0 - 05/0 UP Main (New Delhi - Tilak Bridge Yard)',
    'Km 08/4 - 11/2 DN Main (Anand Vihar - Sahibabad)',
    'Km 14/0 - 16/8 UP Slow (Sahibabad - Chander Nagar)',
    'Km 18/4 - 21/0 DN Slow (Sahibabad Cabin - Ghaziabad)',
    'Km 22/4 - 24/0 UP Main (Ghaziabad West Junction Approach)',
    'Km 25/0 - 27/5 3rd Line (Ghaziabad Marshalling Yard)'
  ],
  'GZB-MB': [
    'Km 32/0 - 35/5 DN Main (Pilkhuwa - Hapur Section)',
    'Km 54/2 - 58/0 UP Main (Hapur - Garhmukteshwar)',
    'Km 82/1 - 85/4 DN Main (Gajraula Junction - Amroha)',
    'Km 110/0 - 113/5 UP Main (Amroha - Moradabad Outer)',
    'Km 138/0 - 141/2 UP Main (Moradabad Yard Interlocking)'
  ],
  'NDLS-AGC': [
    'Km 12/0 - 15/5 UP Main (Tughlakabad - Faridabad)',
    'Km 28/4 - 31/0 DN Main (Faridabad - Ballabhgarh)',
    'Km 45/0 - 48/5 3rd Line (Palwal - Kosi Kalan)',
    'Km 88/2 - 91/0 UP Main (Mathura Junction Yard Approach)',
    'Km 120/0 - 123/5 DN Main (Runkuta - Agra Cantt)'
  ],
  'DLI-RE': [
    'Km 10/0 - 13/2 UP Main (Delhi Sarai Rohilla - Delhi Cantt)',
    'Km 22/5 - 25/8 DN Main (Gurugram - Garhi Harsaru)',
    'Km 42/0 - 45/5 UP Main (Pataudi Road - Rewari Junction)'
  ]
};

export const WORK_SCOPE_PRESETS = [
  {
    label: 'CSM 08-32 Tamping + DGS Dynamic Track Stabilizer (30 km/h TSR)',
    value: 'Plasser Continuous Tamping Machine (CSM 08-32) + Dynamic Track Stabilizer (DGS) + 18 Gangmen. Initial speed restriction 30 km/h per IRPWM Para 814. Form T/409 Caution Order required.'
  },
  {
    label: 'BCM Plasser Quick Screening Machine (Deep Screening + 4 Hoppers)',
    value: 'Ballast Cleaning Machine (BCM) + 4 Material Hopper Wagons (MFI). Full track skeleton screening, 45 km/h Caution Order, simultaneous 25kV power isolation required.'
  },
  {
    label: '8-Wheeler OHE Tower Wagon + 25kV Discharge Grounding (PTW Issued)',
    value: '8-Wheeler OHE Tower Wagon + 25kV discharge earthing rods + 12 TRD Technicians. Power isolation verified under ACTM Vol II Para 17.03 with TPC control.'
  },
  {
    label: 'UNIMAT Points & Crossing Tamper + S&T Disconnection (T/351)',
    value: 'UNIMAT Points & Crossing Tamper + S&T Interlocking Disconnection Notice (Form T/351). Facing points clamped and padlocked during possession.'
  },
  {
    label: 'Rail Grinding Machine (RGM 72-Stone) + Fire Tender Escort',
    value: 'RGM 72-Stone Rail Grinder + Pilot Escort + Water Tender Fire Safety Gang. Form T/409 Caution Order issued across UP/DN corridors.'
  },
  {
    label: 'USFD Double Rail Ultrasonic Tester Trolley + P-Way Gang',
    value: 'USFD Ultrasonic Flaw Tester Trolley + P-Way Weld Inspector Crew. Continuous acoustic track scan with hand tool joint retightening.'
  },
  {
    label: 'Flash Butt Welding Plant + Hydraulic Tensor (tp = 38°C)',
    value: 'Mobile Flash Butt Welding Plant + Hydraulic Tensor. Rail de-stressing at neutral temperature tp = 38°C with mechanical weld trimmers.'
  },
  {
    label: 'MSDAC Axle Counter Test Rig + Track Circuit Overhaul',
    value: 'Multi-Section Digital Axle Counter test kit + insulation joint renewal. Joint S&T and P-Way testing per SEM Chapter 3.'
  }
];

export const TIME_WINDOW_OPTIONS = [
  { window: '01:00 - 03:30', duration: 2.5, label: '01:00 - 03:30 (Midnight Night Shadow Block - 2.5 hrs)' },
  { window: '01:30 - 04:00', duration: 2.5, label: '01:30 - 04:00 (Standard Golden Corridor Window - 2.5 hrs)' },
  { window: '02:00 - 05:00', duration: 3.0, label: '02:00 - 05:00 (Extended Night Mega Window - 3.0 hrs)' },
  { window: '11:00 - 13:30', duration: 2.5, label: '11:00 - 13:30 (Midday Off-Peak Passenger Window - 2.5 hrs)' },
  { window: '12:00 - 14:00', duration: 2.0, label: '12:00 - 14:00 (Freight Corridor Power Block Window - 2.0 hrs)' },
  { window: '23:30 - 02:00', duration: 2.5, label: '23:30 - 02:00 (Late Night Interlocking Transition - 2.5 hrs)' }
];

export const DURATION_OPTIONS = [
  { value: 1.0, label: '1.0 hr (60 mins - Routine Inspection / Point Check)' },
  { value: 1.5, label: '1.5 hrs (90 mins - Urgent Joint Replacement)' },
  { value: 2.0, label: '2.0 hrs (120 mins - OHE Power Isolation)' },
  { value: 2.5, label: '2.5 hrs (150 mins - Standard P-Way Tamping CSM Slot)' },
  { value: 3.0, label: '3.0 hrs (180 mins - Continuous Multi-Unit Maintenance)' },
  { value: 3.5, label: '3.5 hrs (210 mins - Turnout Renewal / Switch Replacement)' },
  { value: 4.0, label: '4.0 hrs (240 mins - Heavy Deep Screening BCM)' },
  { value: 5.0, label: '5.0 hrs (300 mins - Integrated Mega Block / Corridor Shutdown)' }
];

export const BLOCK_ISOLATION_OPTIONS = [
  { value: 'COMBINED', label: 'Combined Integrated Block (Traffic + 25kV OHE Isolation)', traffic: true, power: true },
  { value: 'TRAFFIC_ONLY', label: 'Traffic Block Only (P-Way Track Possession)', traffic: true, power: false },
  { value: 'POWER_ONLY', label: '25kV Power Block Only (Traction Isolation)', traffic: false, power: true },
  { value: 'CAUTION_ONLY', label: 'Caution Order / Speed Restriction Only (No Track Closure)', traffic: false, power: false }
];
