# RAILBLOCK — Pricing Architecture & Strategic Packaging
**Document**: Pricing Model, Packaging Tiers & Financial Metrics Formulation  
**Status**: *Illustrative pricing assumptions — requires customer validation during pilot deployments.*

---

### 1. Pricing Philosophy & Value-Based Anchoring

In railway infrastructure operations, pricing cannot be derived merely on cost-plus cloud compute or engineer hours. It must be anchored to the **quantifiable economic cost of unmanaged railway downtime and train detention**:
- A single hour of daytime track possession on a High Density Network (HDN) corridor detains 4 to 8 passenger/freight trains, generating direct detention penalties, crew overtime, and freight diversion losses estimated at ₹2.5 Lakhs to ₹6.0 Lakhs per incident.
- When multi-department maintenance is scheduled serially rather than bundled concurrently, a division consumes 1,200 to 1,800 daytime corridor hours annually across its sections.
- Saving just **100 hours of track downtime annually** creates ₹2.5 Crores to ₹5.0 Crores in operational efficiency and freight throughput capacity for a railway division.

RAILBLOCK's pricing captures approximately **8% to 15% of the total measurable operational economic surplus** generated for the railway administration, ensuring an undeniable ROI ratio exceeding 6x to 10x.

---

### 2. Commercial Packaging & Pricing Tiers

```
┌────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                   RAILBLOCK COMMERCIAL TIERS OVERVIEW                                  │
├─────────────────────┬───────────────────┬────────────────────┬───────────────────┬─────────────────────┤
│ TIER 1: SANDBOX     │ TIER 2: PILOT POC │ TIER 3: DIVISION   │ TIER 4: ZONAL     │ TIER 5: NATIONAL    │
│ (Free / Evaluation) │ (60–90 Days PoV)  │ (Full Production)  │ (Multi-Division)  │ (Pan-Railway Board) │
├─────────────────────┼───────────────────┼────────────────────┼───────────────────┼─────────────────────┤
│ Price: ₹0           │ Price: ₹8.5 Lakhs │ Price: ₹45 Lakhs/yr│ Price: ₹2.2 Cr/yr │ Price: ₹10.5 Cr/yr  │
│ (Hosted Demo)       │ (Direct Sanction) │ (Annual License)   │ (4–6 Divisions)   │ (Full Zone Rollout) │
├─────────────────────┼───────────────────┼────────────────────┼───────────────────┼─────────────────────┤
│ • Pre-loaded sample │ • 1 Section (e.g. │ • 1 Full Division  │ • 1 Full Zone     │ • All 17 Zones /    │
│   corridors (NDLS-  │   NDLS-GZB, 50 km)│   (500–1200 km)    │   (4–6 Divisions) │   70 Divisions      │
│   GZB, DDU-PRYJ)    │ • Live data test  │ • Full P-Way, TRD, │ • Zonal HQ PCOM/  │ • Direct CRIS-COA / │
│ • 50 synthetic tasks│ • 2-Pass CSP Opt  │   S&T integration  │   CPTM Dashboard  │   TMS Server Sync   │
│ • Basic conflict    │ • Conflict Matrix │ • Cryptographic    │ • Inter-division  │ • Enterprise SSO /  │
│   matrix preview    │ • HITL Workflow   │   Digital Sigs     │   boundary deconf │   RailNet VPN Node  │
│ • Community support │ • Dedicated Onsite│ • Level-2 24/7 SLA │ • Level-1 Dedicated│ • Dedicated 24/7   │
│                     │   Field Engineer  │ • 20% AMC Year 2+  │   Zonal Support   │   War Room Ops      │
└─────────────────────┴───────────────────┴────────────────────┴───────────────────┴─────────────────────┘
```

---

### 3. Detailed Tier Specifications (All Figures in INR)

#### Tier 1: Interactive Sandbox / Evaluation (Free)
- **Target Audience**: Divisional Operating Officers evaluating the software during initial discovery workshops.
- **Scope**: Pre-packaged Docker container or cloud sandbox with anonymized synthetic data for 2 corridors.
- **Capabilities**: Requisition submission, visual conflict matrix, sample 2-pass CSP run, demo RAIL-GPT regulatory chat.
- **Commercial Goal**: Build user champions among Senior Section Engineers (SSE) and Assistant Operating Managers (AOM).

#### Tier 2: Field Proof-of-Value Pilot (₹7.5 Lakhs – ₹10 Lakhs One-Time)
- **Procurement Vehicle**: DRM Petty Works / Incubation Sanction (under financial powers for trial innovations up to ₹10 Lakhs without open tender).
- **Duration**: 60 to 90 calendar days.
- **Scope**: Exactly 1 high-density section (e.g., Ghaziabad – Aligarh or New Delhi – Panipat).
- **Deliverables**:
  - Live data ingestion from section register.
  - Side-by-side shadow scheduling with manual control register.
  - Formal joint KPI evaluation report signed off by Sr. DOM.
  - Full credit of pilot fee toward Year 1 full license upon conversion.

#### Tier 3: Production Division Enterprise License (₹40 Lakhs – ₹50 Lakhs / Year)
- **Core Pricing Metric**: Per Railway Division per year.
- **Average Contract Value (ACV)**: **₹45.0 Lakhs / year**.
- **One-Time Implementation & Topology Mapping**: ₹15.0 Lakhs (Year 1 only).
- **First-Year Total Contract Value (TCV)**: ₹60.0 Lakhs.
- **Year 2 Onward Annual Maintenance Contract (AMC)**: ₹9.0 Lakhs / year (20% of software license).
- **Included Scope**:
  - Unlimited tasks, corridors, and users within the division.
  - Complete multi-department Shadow Bundling engine.
  - Cryptographic digital approval gate (`IR-CRIS-SIG`).
  - Full RAIL-GPT RAG regulatory copilot.
  - 99.5% uptime SLA with 4-hour critical incident resolution.

#### Tier 4: Zonal Enterprise License (₹1.8 Crores – ₹2.5 Crores / Year)
- **Target Customer**: Zonal Headquarters (e.g. Northern Railway, Western Railway, East Central Railway).
- **Scope**: Covers all 4 to 6 divisions within the zone.
- **Average Contract Value (ACV)**: **₹2.10 Crores / year**.
- **Implementation & Network Topology Integration**: ₹50.0 Lakhs (covers all divisions).
- **Strategic Value**: Includes cross-divisional corridor boundary deconfliction, zonal punctuality monitoring, and executive CPTM/PCOM analytics.

#### Tier 5: Secondary Infrastructure & Private Industrial Rail
- **Target Customers**: DFCCIL, Metro Rail (DMRC, BMRCL), Major Ports (JNPT, Adani Ports), Coal India MGR.
- **Pricing Dimension**: Per Corridor / Per Month SaaS subscription.
- **Pricing**: ₹1.75 Lakhs – ₹3.50 Lakhs per designated corridor per month (₹21.0 Lakhs – ₹42.0 Lakhs per year).
- **Hosting**: Secure dedicated private cloud managed by RAILBLOCK.

---

### 4. Optional Modular Add-Ons

| Module Add-On | Pricing (Per Division) | Target Buyer & Justification |
| :--- | :--- | :--- |
| **RAILBLOCK Digital Twin Simulator** | ₹8.0 Lakhs / year | Planning / Timetable Branch: Runs "What-If" weather/fog and speed restriction timetable stress-testing. |
| **Radio VHF Voice Memo NLP Ingestion** | ₹6.0 Lakhs / year | Control Office: Transcribes field engineer radio calls and auto-populates task requisitions. |
| **Automated Caution Order Generator** | ₹4.0 Lakhs / year | Safety Branch: Generates official telegraphic caution order memos with digital dispatch verification. |
| **Premium Historical Bottleneck Analytics** | ₹5.0 Lakhs / year | Divisional Railway Manager: Monthly automated executive reports on chronic maintenance deferrals. |

---

### 5. Financial SaaS Metrics Formulation

To evaluate the health of RAILBLOCK as an enterprise business, we formulate standard recurring revenue metrics based on the Tier 3 (Division) and Tier 4 (Zonal) contract structures:

$$\text{ACV} = \text{Annual Software License} = \text{₹45.0 Lakhs per Division}$$

$$\text{First Year TCV} = \text{License (₹45L)} + \text{Implementation (₹15L)} = \text{₹60.0 Lakhs}$$

$$\text{Annual Recurring Revenue (ARR)} = \sum (\text{Active Division Licenses} \times \text{ACV}) + \sum (\text{Active AMC Contracts})$$

$$\text{Monthly Recurring Revenue (MRR)} = \frac{\text{ARR}}{12}$$

$$\text{Average Revenue Per Unit (ARPU)} = \frac{\text{Gross Revenue}}{\text{Total Active Operational Divisions}}$$

---

### 6. Illustrative Customer Revenue Scenarios

#### Scenario A: Early Commercial Launch (End of Year 1)
- **Active Customers**: 2 Divisions (e.g., Delhi Division, Northern Railway + Prayagraj Division, North Central Railway).
- **License Revenue**: $2 \times ₹45.0\text{ Lakhs} = ₹90.0\text{ Lakhs}$.
- **Implementation Revenue**: $2 \times ₹15.0\text{ Lakhs} = ₹30.0\text{ Lakhs}$.
- **Gross Revenue (Year 1)**: **₹1.20 Crores** ($12.0\text{ Million INR}$).
- **Exit ARR**: **₹90.0 Lakhs** ($\text{MRR} = ₹7.5\text{ Lakhs}$).

#### Scenario B: Growth & Expansion (End of Year 2)
- **Active Customers**: 8 IR Divisions + 1 Metro Rail Network (DMRC).
- **License Revenue (IR)**: $8 \times ₹45.0\text{ Lakhs} = ₹3.60\text{ Crores}$.
- **AMC on Year 1 Cohort**: $2 \times ₹9.0\text{ Lakhs} = ₹18.0\text{ Lakhs}$.
- **Implementation on New Cohort (6 Divs)**: $6 \times ₹15.0\text{ Lakhs} = ₹90.0\text{ Lakhs}$.
- **Metro SaaS Contract**: $1 \times ₹30.0\text{ Lakhs} = ₹30.0\text{ Lakhs}$.
- **Gross Revenue (Year 2)**: **₹4.98 Crores** ($49.8\text{ Million INR}$).
- **Exit ARR**: **₹4.08 Crores** ($\text{MRR} = ₹34.0\text{ Lakhs}$).

#### Scenario C: Scale & Zonal Contracts (End of Year 3)
- **Active Customers**: 22 IR Divisions (including 2 full Zonal Enterprise rate contracts) + 2 DFCCIL Corridors + 2 Metros.
- **Gross Revenue (Year 3)**: **₹14.85 Crores** ($148.5\text{ Million INR}$).
- **Exit ARR**: **₹12.20 Crores** ($\text{MRR} = ₹1.01\text{ Crores}$).
