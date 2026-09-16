"""
RAILBLOCK Complete Business Plan & Commercialization Dossier PDF Generator
Generates a publication-quality executive PDF using ReportLab.
"""
import os
import sys
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))
        
        # Don't draw header on cover page
        if self._pageNumber > 1:
            # Header
            self.drawString(40, 805, "RAILBLOCK — Commercialization Blueprint & Business Model Plan (SIH PS 26027)")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(40, 800, 555, 800)
            
            # Footer
            self.line(40, 45, 555, 45)
            self.drawString(40, 32, "CONFIDENTIAL — FOR INVESTORS & RAILWAY ADMINISTRATION ONLY")
            page_text = f"Page {self._pageNumber} of {page_count}"
            self.drawRightString(555, 32, page_text)
        self.restoreState()

def build_pdf(filename="RAILBLOCK_COMPLETE_BUSINESS_PLAN.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        leftMargin=40,
        rightMargin=40,
        topMargin=50,
        bottomMargin=55
    )

    styles = getSampleStyleSheet()

    # Color Palette
    primary = colors.HexColor("#0F2027")       # Deep Navy
    secondary = colors.HexColor("#1E3A8A")     # Royal Blue
    accent = colors.HexColor("#0284C7")        # Cyan Blue
    dark = colors.HexColor("#0F172A")          # Slate Dark
    light_bg = colors.HexColor("#F8FAFC")      # Slate Light
    border_col = colors.HexColor("#E2E8F0")    # Border Grey
    gold = colors.HexColor("#D97706")          # Amber / Gold
    alert_red = colors.HexColor("#DC2626")     # Alert Red

    # Custom Typography Styles
    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=26,
        leading=32,
        textColor=primary,
        alignment=0,
        spaceAfter=10
    )

    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=13,
        leading=18,
        textColor=secondary,
        alignment=0,
        spaceAfter=15
    )

    meta_style = ParagraphStyle(
        'CoverMeta',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=14,
        textColor=colors.HexColor("#475569")
    )

    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=19,
        textColor=primary,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'H2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=secondary,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=dark,
        spaceAfter=5
    )

    bullet_style = ParagraphStyle(
        'BulletText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=dark,
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=3
    )

    callout_style = ParagraphStyle(
        'CalloutText',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=12,
        textColor=primary
    )

    tbl_header_style = ParagraphStyle(
        'TblHdr',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=10,
        textColor=colors.white,
        alignment=1
    )

    tbl_cell_style = ParagraphStyle(
        'TblCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.5,
        leading=10,
        textColor=dark
    )

    tbl_cell_bold = ParagraphStyle(
        'TblCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=10,
        textColor=dark
    )

    story = []

    # =========================================================================
    # COVER PAGE
    # =========================================================================
    story.append(Spacer(1, 40))
    story.append(Paragraph("RAILBLOCK (v3.0)", title_style))
    story.append(Paragraph("AI-Assisted Automatic Block Planning & Railway Maintenance Scheduling System", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=3, color=secondary, spaceBefore=5, spaceAfter=20))
    
    cover_table_data = [
        [Paragraph("<b>Institutional Context:</b>", callout_style), Paragraph("Smart India Hackathon — Problem Statement PS 26027", body_style)],
        [Paragraph("<b>Target Customer:</b>", callout_style), Paragraph("Indian Railways (70 Operating Divisions, 17 Zonal Railways), DFCCIL & Rail Metros", body_style)],
        [Paragraph("<b>Corporate Entity:</b>", callout_style), Paragraph("RailBlock Technologies Private Limited (Incubating)", body_style)],
        [Paragraph("<b>Document Classification:</b>", callout_style), Paragraph("Commercialization Blueprint, SaaS Architecture & Financial Pro-Forma", body_style)],
        [Paragraph("<b>Governance Invariant:</b>", callout_style), Paragraph("<b>NO EXPLICIT AUTHORIZED HUMAN ACTION = NO APPROVAL</b>", body_style)],
        [Paragraph("<b>Publication Date:</b>", callout_style), Paragraph("September 2026 | Production Version 3.0", body_style)],
    ]
    cover_table = Table(cover_table_data, colWidths=[150, 365])
    cover_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), light_bg),
        ('BOX', (0,0), (-1,-1), 1, border_col),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_col),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(cover_table)

    story.append(Spacer(1, 35))
    story.append(Paragraph("<b>CONFIDENTIALITY NOTICE:</b> The information contained in this strategic document is proprietary to RailBlock Technologies Private Limited and prepared strictly for evaluation by designated railway authorities, government innovation panels, and accredited investment partners.", meta_style))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 1: EXECUTIVE SUMMARY
    # =========================================================================
    story.append(Paragraph("1. Executive Summary & Multi-Audience Pitches", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=border_col, spaceAfter=8))
    
    story.append(Paragraph("<b>The 100-Word Vision:</b> RAILBLOCK is an enterprise railway intelligence platform solving the multibillion-rupee maintenance gridlock in Indian Railways. Operating on a strict governance invariant—<b>NO EXPLICIT AUTHORIZED HUMAN ACTION = NO APPROVAL</b>—RAILBLOCK combines predictive machine learning with a deterministic 2-pass Constraint Satisfaction Problem (CSP) optimizer, multi-department Shadow Block Bundling, and a regulatory RAG copilot (RAIL-GPT). It enables section controllers to compress 4-to-6-hour manual block planning cycles into minutes, eliminating physical track collisions and slashing corridor possession downtime by 40%–60%. Targeted at 70 railway divisions at ₹45 Lakhs/year, RAILBLOCK creates massive capacity without laying a single new rail.", body_style))
    story.append(Spacer(1, 6))

    pitches_data = [
        [Paragraph("<b>Audience</b>", tbl_header_style), Paragraph("<b>Strategic Pitch Positioning</b>", tbl_header_style)],
        [
            Paragraph("<b>Railway Operating Officers (Sr. DOM / CPTM)</b>", tbl_cell_bold),
            Paragraph("A military-grade co-pilot for the Section Controller. Ingests all departmental demands, evaluates G&SR/IRPWM safety rules, and generates a proposed Master Schedule that shadow-bundles P-Way, TRD, and S&T into optimal night gaps. Cuts planning cycles from 4.5 hours to 15 minutes while preserving 100% controller legal accountability.", tbl_cell_style)
        ],
        [
            Paragraph("<b>Enterprise SaaS Investors</b>", tbl_cell_bold),
            Paragraph("A mission-critical B2G vertical SaaS platform modernizing the world's 4th largest railway network. ₹45L ACV per division with an 85%+ gross margin and 1.6-month payback. Scalable across 70 IR divisions, DFCCIL, and 16 rapid transit metros, delivering an LTV/CAC ratio of ~49x.", tbl_cell_style)
        ],
        [
            Paragraph("<b>Private Infrastructure & Metros (DFCCIL / DMRC)</b>", tbl_cell_bold),
            Paragraph("Predictive possession management eliminating costly morning commuter rush delays and heavy container freight holding. Integrates ML duration and overrun prediction with What-If Digital Twin timetable stress-testing.", tbl_cell_style)
        ]
    ]
    t_pitches = Table(pitches_data, colWidths=[140, 375])
    t_pitches.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), secondary),
        ('BOX', (0,0), (-1,-1), 1, border_col),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_col),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_pitches)
    story.append(Spacer(1, 10))

    # =========================================================================
    # SECTION 2: THE OPERATIONAL PROBLEM & ROI
    # =========================================================================
    story.append(Paragraph("2. The Railway Problem & Quantified Value Framework", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=border_col, spaceAfter=8))
    
    story.append(Paragraph("Indian Railways runs over 13,000 passenger and 8,000 freight trains daily over a network with 120%+ line capacity utilization on major corridors. Infrastructure maintenance requires track possessions (traffic and power blocks). However, manual planning creates three critical crises:", body_style))
    
    story.append(Paragraph("• <b>Departmental Fragmentation:</b> Civil (P-Way), Electrical (TRD), and Signaling (S&T) submit requisitions via disjoint phone calls and paper registers, leading to frequent miscommunications.", bullet_style))
    story.append(Paragraph("• <b>Physical Collision Hazards:</b> Manual charting fails to catch multi-mile spatial overlaps, resulting in dangerous site clashes or last-minute block cancellations.", bullet_style))
    story.append(Paragraph("• <b>The Serial Possession Penalty:</b> Corridors are blocked 3 to 4 times a day across disjoint daytime intervals instead of a single coordinated window, draining over 1,500 corridor hours per division annually.", bullet_style))
    story.append(Spacer(1, 6))

    roi_data = [
        [Paragraph("<b>Operational Metric</b>", tbl_header_style), Paragraph("<b>Traditional Baseline</b>", tbl_header_style), Paragraph("<b>RAILBLOCK Impact</b>", tbl_header_style), Paragraph("<b>Annual Value to Division</b>", tbl_header_style)],
        [Paragraph("Corridor Possession Downtime", tbl_cell_bold), Paragraph("1,800 hrs/yr (serial blocks)", tbl_cell_style), Paragraph("40%–60% reduction via Bundling", tbl_cell_style), Paragraph("<b>₹2.88 Crores</b> (Reclaimed freight capacity)", tbl_cell_style)],
        [Paragraph("Block Overrun Passenger Delays", tbl_cell_bold), Paragraph("12,000 delay mins/yr", tbl_cell_style), Paragraph("60% reduction via ML Buffers", tbl_cell_style), Paragraph("<b>₹1.80 Crores</b> (Punctuality penalty savings)", tbl_cell_style)],
        [Paragraph("Controller Planning Cycle Time", tbl_cell_bold), Paragraph("4.0 to 6.0 hours daily", tbl_cell_style), Paragraph("< 15 mins (85% reduction)", tbl_cell_style), Paragraph("<b>₹0.35 Crores</b> (Labor & dispatch efficiency)", tbl_cell_style)],
        [Paragraph("<b>TOTAL ANNUAL OPERATIONAL BENEFIT</b>", tbl_cell_bold), Paragraph("-", tbl_cell_style), Paragraph("-", tbl_cell_style), Paragraph("<b>₹5.03 Crores / Year</b>", tbl_cell_bold)],
        [Paragraph("<b>Customer First-Year Investment</b>", tbl_cell_bold), Paragraph("License: ₹45L | Impl: ₹15L", tbl_cell_style), Paragraph("First-Year TCV", tbl_cell_style), Paragraph("<b>₹0.60 Crores (₹60.0 Lakhs)</b>", tbl_cell_bold)],
        [Paragraph("<b>NET FIRST-YEAR SURPLUS & ROI</b>", tbl_cell_bold), Paragraph("-", tbl_cell_style), Paragraph("<b>Payback: < 45 Days</b>", tbl_cell_bold), Paragraph("<b>₹4.43 Cr Surplus (738% ROI)</b>", tbl_cell_bold)],
    ]
    t_roi = Table(roi_data, colWidths=[120, 110, 130, 155])
    t_roi.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), primary),
        ('BACKGROUND', (0,4), (-1,4), light_bg),
        ('BACKGROUND', (0,6), (-1,6), colors.HexColor("#ECFDF5")),
        ('BOX', (0,0), (-1,-1), 1, border_col),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_col),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_roi)
    story.append(PageBreak())

    # =========================================================================
    # SECTION 3: SYSTEM ARCHITECTURE & CODEBASE INVENTORY
    # =========================================================================
    story.append(Paragraph("3. Technical Architecture & Actual Codebase Inventory", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=border_col, spaceAfter=8))
    
    story.append(Paragraph("RAILBLOCK is an enterprise-grade, containerized software platform engineered to operate securely within air-gapped Indian Railways control room environments (RailNet).", body_style))
    
    inv_data = [
        [Paragraph("<b>Module</b>", tbl_header_style), Paragraph("<b>Repository File</b>", tbl_header_style), Paragraph("<b>Implementation Status</b>", tbl_header_style), Paragraph("<b>Core Architecture Function</b>", tbl_header_style)],
        [Paragraph("Core Backend & Migrations", tbl_cell_bold), Paragraph("app/main.py, db_models.py", tbl_cell_style), Paragraph("<b>Fully Implemented (A)</b>", tbl_cell_style), Paragraph("FastAPI, PostgreSQL 16, Alembic transactional DDL.", tbl_cell_style)],
        [Paragraph("Security & PBKDF2 RBAC", tbl_cell_bold), Paragraph("app/auth.py", tbl_cell_style), Paragraph("<b>Fully Implemented (A)</b>", tbl_cell_style), Paragraph("PBKDF2-HMAC-SHA256, JWT tokens, 5 railway roles.", tbl_cell_style)],
        [Paragraph("Deterministic Conflict Engine", tbl_cell_bold), Paragraph("services/conflict_detector.py", tbl_cell_style), Paragraph("<b>Fully Implemented (A)</b>", tbl_cell_style), Paragraph("Strict interval intersection, 4 conflict categories.", tbl_cell_style)],
        [Paragraph("2-Pass CSP Solver & Bundler", tbl_cell_bold), Paragraph("routers/optimization.py", tbl_cell_style), Paragraph("<b>Fully Implemented (A)</b>", tbl_cell_style), Paragraph("Shadow Bundler, hard collision guard, proposed status.", tbl_cell_style)],
        [Paragraph("HITL Safety & Digital Signatures", tbl_cell_bold), Paragraph("routers/schedules.py, hitl.py", tbl_cell_style), Paragraph("<b>Fully Implemented (A)</b>", tbl_cell_style), Paragraph("HTTP 409 conflict guard, IR-CRIS-SIG digital signature.", tbl_cell_style)],
        [Paragraph("Regulatory RAG (RAIL-GPT)", tbl_cell_bold), Paragraph("app/rag/engine.py", tbl_cell_style), Paragraph("<b>Fully Implemented (A)</b>", tbl_cell_style), Paragraph("G&SR, ACTM, IRPWM citation extraction.", tbl_cell_style)],
        [Paragraph("Realtime Broadcast", tbl_cell_bold), Paragraph("app/realtime.py", tbl_cell_style), Paragraph("<b>Fully Implemented (A)</b>", tbl_cell_style), Paragraph("WebSocket / SSE event streaming.", tbl_cell_style)],
        [Paragraph("ML Overrun & Buffer Estimator", tbl_cell_bold), Paragraph("routers/ml_optimization.py", tbl_cell_style), Paragraph("<b>Partially Implemented (B)</b>", tbl_cell_style), Paragraph("Parametric Sigmoid model; ready for XGBoost.", tbl_cell_style)],
        [Paragraph("Digital Twin Scenario Simulator", tbl_cell_bold), Paragraph("routers/ai_copilot.py", tbl_cell_style), Paragraph("<b>Partially Implemented (B)</b>", tbl_cell_style), Paragraph("Weather/fog delay model; needs timetable micro-sim.", tbl_cell_style)],
        [Paragraph("VHF Voice Memo NLP Parser", tbl_cell_bold), Paragraph("routers/ai_copilot.py", tbl_cell_style), Paragraph("<b>Prototype (C)</b>", tbl_cell_style), Paragraph("Regex/keyword slot-filler; needs fine-tuned Whisper.", tbl_cell_style)],
        [Paragraph("Live CRIS-COA/TMS Direct Sync", tbl_cell_bold), Paragraph("routers/ingest.py, sync.py", tbl_cell_style), Paragraph("<b>Roadmap (D)</b>", tbl_cell_style), Paragraph("Currently staging CSV/JSON; needs CRIS clearance.", tbl_cell_style)],
    ]
    t_inv = Table(inv_data, colWidths=[110, 115, 105, 185])
    t_inv.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), secondary),
        ('BOX', (0,0), (-1,-1), 1, border_col),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_col),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_inv)
    story.append(Spacer(1, 10))

    # =========================================================================
    # SECTION 4: GOVERNANCE INVARIANT & AI VALUE
    # =========================================================================
    story.append(Paragraph("4. AI/ML Business Value & The Governance Invariant", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=border_col, spaceAfter=8))
    
    story.append(Paragraph("<b>The Core Commercial Invariant:</b> In critical railway operations, autonomous artificial intelligence is legally inadmissible. RAILBLOCK strictly enforces the rule:", body_style))
    story.append(Paragraph("<b>\"Machine Learning Predicts. Constraint Solvers Schedule. Rules Constrain. Authorized Humans Approve.\"</b>", callout_style))
    story.append(Spacer(1, 4))
    
    story.append(Paragraph("1. <b>ML Predictive Layer:</b> Analyzes historical task parameters, departmental overheads (Engineering 1.14x, TRD 1.08x), and weather factors to predict actual task duration, overrun risk, and required safety buffers.", body_style))
    story.append(Paragraph("2. <b>Deterministic CSP Solver:</b> Packs tasks into corridor night windows while enforcing hard physical separation. It proposes candidate schedules with status <code>Proposed</code> and <code>PENDING_REVIEW</code>.", body_style))
    story.append(Paragraph("3. <b>HTTP 409 Safety Gate:</b> If any active open conflict exists on tasks in the block, the approval API strictly returns an unbypassable HTTP 409 Conflict error.", body_style))
    story.append(Paragraph("4. <b>Human Controller Sign-Off:</b> The Section Controller reviews the explainable rationale, validates G&SR safety clauses, and signs with a cryptographic digital signature (<code>IR-CRIS-SIG</code>). Full legal accountability remains with the certified railway official.", body_style))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 5: COMMERCIAL MODEL & PRICING
    # =========================================================================
    story.append(Paragraph("5. Commercial Packaging & Pricing Strategy", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=border_col, spaceAfter=8))
    
    story.append(Paragraph("<i>*Illustrative commercial pricing assumptions — subject to field pilot validation.</i>", ParagraphStyle('Sub', parent=styles['Normal'], fontName='Helvetica-Oblique', fontSize=8, textColor=colors.HexColor("#64748B"), spaceAfter=6)))
    
    pricing_data = [
        [Paragraph("<b>Tier Name</b>", tbl_header_style), Paragraph("<b>Target Customer</b>", tbl_header_style), Paragraph("<b>Price (INR)</b>", tbl_header_style), Paragraph("<b>Billing Unit</b>", tbl_header_style), Paragraph("<b>Included Capabilities</b>", tbl_header_style)],
        [Paragraph("<b>Tier 1: Sandbox</b>", tbl_cell_bold), Paragraph("Evaluation Officers", tbl_cell_style), Paragraph("Free", tbl_cell_bold), Paragraph("Hosted Trial", tbl_cell_style), Paragraph("Synthetic corridors, 50 sample tasks, demo RAG.", tbl_cell_style)],
        [Paragraph("<b>Tier 2: PoV Pilot</b>", tbl_cell_bold), Paragraph("Single Division (Trial)", tbl_cell_style), Paragraph("₹8.5 Lakhs", tbl_cell_bold), Paragraph("60–90 Day Trial", tbl_cell_style), Paragraph("1 congested section, live shadow mode, joint KPI audit.", tbl_cell_style)],
        [Paragraph("<b>Tier 3: Division (Core)</b>", tbl_cell_bold), Paragraph("Full IR Division", tbl_cell_style), Paragraph("₹45.0 Lakhs / yr", tbl_cell_bold), Paragraph("Annual License", tbl_cell_style), Paragraph("Full division network, CSP optimizer, digital sigs, 24/7 SLA.", tbl_cell_style)],
        [Paragraph("<b>Tier 4: Zonal Enterprise</b>", tbl_cell_bold), Paragraph("Zonal HQ (4–6 Divs)", tbl_cell_style), Paragraph("₹2.10 Crores / yr", tbl_cell_bold), Paragraph("Zonal Rate Contract", tbl_cell_style), Paragraph("Multi-division bundle, cross-border deconfliction, CPTM dash.", tbl_cell_style)],
        [Paragraph("<b>Tier 5: Secondary Infra</b>", tbl_cell_bold), Paragraph("DFCCIL / Rail Metros", tbl_cell_style), Paragraph("₹2.5L / corridor / mo", tbl_cell_bold), Paragraph("Private Cloud SaaS", tbl_cell_style), Paragraph("Dedicated corridor tracking, Digital Twin scenario tester.", tbl_cell_style)],
    ]
    t_pricing = Table(pricing_data, colWidths=[95, 95, 90, 85, 150])
    t_pricing.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), primary),
        ('BACKGROUND', (0,3), (-1,3), colors.HexColor("#EFF6FF")),
        ('BOX', (0,0), (-1,-1), 1, border_col),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_col),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_pricing)
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>One-Time Setup & Ongoing Support:</b>", h2_style))
    story.append(Paragraph("• <b>Implementation & Topology Mapping:</b> ₹15.0 Lakhs per division (Year 1 only) covering GIS mapping and control room setup.", bullet_style))
    story.append(Paragraph("• <b>Annual Maintenance Contract (AMC):</b> 20% of annual software license (₹9.0 Lakhs/yr) starting Year 2 covering G&SR rule updates, model retraining, and 4-hour critical bug resolution.", bullet_style))
    story.append(Spacer(1, 10))

    # =========================================================================
    # SECTION 6: 3-YEAR FINANCIAL MODEL
    # =========================================================================
    story.append(Paragraph("6. 3-Year Financial Model & Profitability Projections", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=border_col, spaceAfter=8))
    
    fin_data = [
        [Paragraph("<b>Financial Metric (in ₹ Lakhs)</b>", tbl_header_style), Paragraph("<b>Year 1 (FY27)</b>", tbl_header_style), Paragraph("<b>Year 2 (FY28)</b>", tbl_header_style), Paragraph("<b>Year 3 (FY29)</b>", tbl_header_style)],
        [Paragraph("<b>Active Operational Customers (Divisions)</b>", tbl_cell_bold), Paragraph("2 Divisions", tbl_cell_style), Paragraph("9 Customers (8 Div + 1 Metro)", tbl_cell_style), Paragraph("26 Customers (22 Div + 4 Sec)", tbl_cell_style)],
        [Paragraph("Recurring Software Licenses", tbl_cell_style), Paragraph("₹90.00", tbl_cell_style), Paragraph("₹385.00", tbl_cell_style), Paragraph("₹1,080.00", tbl_cell_style)],
        [Paragraph("Implementation & Data Engineering", tbl_cell_style), Paragraph("₹30.00", tbl_cell_style), Paragraph("₹95.00", tbl_cell_style), Paragraph("₹270.00", tbl_cell_style)],
        [Paragraph("Annual Maintenance Contracts (AMC)", tbl_cell_style), Paragraph("₹0.00", tbl_cell_style), Paragraph("₹18.00", tbl_cell_style), Paragraph("₹95.00", tbl_cell_style)],
        [Paragraph("Modular Add-Ons (Digital Twin / Voice)", tbl_cell_style), Paragraph("₹0.00", tbl_cell_style), Paragraph("₹15.00", tbl_cell_style), Paragraph("₹65.00", tbl_cell_style)],
        [Paragraph("<b>GROSS REVENUE (INR)</b>", tbl_cell_bold), Paragraph("<b>₹120.00 Lakhs (₹1.20 Cr)</b>", tbl_cell_bold), Paragraph("<b>₹513.00 Lakhs (₹5.13 Cr)</b>", tbl_cell_bold), Paragraph("<b>₹1,510.00 Lakhs (₹15.10 Cr)</b>", tbl_cell_bold)],
        [Paragraph("Cost of Goods Sold (COGS)", tbl_cell_style), Paragraph("₹30.70", tbl_cell_style), Paragraph("₹88.50", tbl_cell_style), Paragraph("₹213.00", tbl_cell_style)],
        [Paragraph("<b>GROSS PROFIT & MARGIN</b>", tbl_cell_bold), Paragraph("<b>₹89.30 Lakhs (74.4%)</b>", tbl_cell_bold), Paragraph("<b>₹424.50 Lakhs (82.7%)</b>", tbl_cell_bold), Paragraph("<b>₹1,297.00 Lakhs (85.9%)</b>", tbl_cell_bold)],
        [Paragraph("Operating Expenses (OPEX: R&D, S&M, G&A)", tbl_cell_style), Paragraph("₹117.50", tbl_cell_style), Paragraph("₹272.00", tbl_cell_style), Paragraph("₹523.00", tbl_cell_style)],
        [Paragraph("<b>EBITDA / OPERATING PROFIT</b>", tbl_cell_bold), Paragraph("<b>-₹28.20 Lakhs</b>", tbl_cell_bold), Paragraph("<b>+₹152.50 Lakhs (+₹1.52 Cr)</b>", tbl_cell_bold), Paragraph("<b>+₹774.00 Lakhs (+₹7.74 Cr)</b>", tbl_cell_bold)],
        [Paragraph("<b>EBITDA Margin (%)</b>", tbl_cell_bold), Paragraph("<i>-23.5%</i>", tbl_cell_style), Paragraph("<b>+29.7% (Profitable)</b>", tbl_cell_bold), Paragraph("<b>+51.3% Margin</b>", tbl_cell_bold)],
        [Paragraph("Provision for Taxes (25%)", tbl_cell_style), Paragraph("₹0.00", tbl_cell_style), Paragraph("₹36.10", tbl_cell_style), Paragraph("₹189.00", tbl_cell_style)],
        [Paragraph("<b>NET PROFIT AFTER TAX (PAT)</b>", tbl_cell_bold), Paragraph("<b>-₹31.70 Lakhs</b>", tbl_cell_bold), Paragraph("<b>+₹108.40 Lakhs (+₹1.08 Cr)</b>", tbl_cell_bold), Paragraph("<b>+₹567.00 Lakhs (+₹5.67 Cr)</b>", tbl_cell_bold)],
    ]
    t_fin = Table(fin_data, colWidths=[180, 110, 110, 115])
    t_fin.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), secondary),
        ('BACKGROUND', (0,6), (-1,6), light_bg),
        ('BACKGROUND', (0,10), (-1,10), colors.HexColor("#EFF6FF")),
        ('BOX', (0,0), (-1,-1), 1, border_col),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_col),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_fin)
    story.append(PageBreak())

    # =========================================================================
    # SECTION 7: GTM & GOVERNMENT PROCUREMENT
    # =========================================================================
    story.append(Paragraph("7. Go-To-Market & Government Procurement Playbook", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=border_col, spaceAfter=8))
    
    story.append(Paragraph("Government software procurement is notorious for long sales cycles (12–18 months). RAILBLOCK circumvents standard tender friction through three strategic pathways:", body_style))

    proc_data = [
        [Paragraph("<b>Procurement Channel</b>", tbl_header_style), Paragraph("<b>Financial Threshold</b>", tbl_header_style), Paragraph("<b>Statutory Mechanism & Fast-Track Advantage</b>", tbl_header_style)],
        [
            Paragraph("<b>Pathway A: DRM Innovation Trial</b>", tbl_cell_bold),
            Paragraph("Up to ₹10 Lakhs", tbl_cell_style),
            Paragraph("Sanctioned directly by Divisional Railway Manager under discretionary experimental powers (GFR Rule 149/154). 30–45 day execution; perfect for Pilot Proof-of-Value.", tbl_cell_style)
        ],
        [
            Paragraph("<b>Pathway B: Proprietary Article Certificate (PAC)</b>", tbl_cell_bold),
            Paragraph("Up to ₹50 Lakhs", tbl_cell_style),
            Paragraph("GFR Rule 166 single-source procurement based on RAILBLOCK's proprietary IP in multi-department Shadow Bundling and Indian Railways Regulatory RAG.", tbl_cell_style)
        ],
        [
            Paragraph("<b>Pathway C: Strategic SI / PSU Alliance</b>", tbl_cell_bold),
            Paragraph("₹50 Lakhs – ₹10 Crores+", tbl_cell_style),
            Paragraph("Partnering with RailTel (inter-PSU service agreement without tender) or prime EPCs (L&T, Siemens) to bundle RAILBLOCK inside major turnkey signaling tenders.", tbl_cell_style)
        ]
    ]
    t_proc = Table(proc_data, colWidths=[140, 100, 275])
    t_proc.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), primary),
        ('BOX', (0,0), (-1,-1), 1, border_col),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_col),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_proc)
    story.append(Spacer(1, 12))

    # =========================================================================
    # SECTION 8: COMPETITIVE ANALYSIS & MOAT
    # =========================================================================
    story.append(Paragraph("8. Competitive Landscape & Defensive Moat", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=border_col, spaceAfter=8))
    
    story.append(Paragraph("RAILBLOCK occupies an uncrowded whitespace between transactional execution logs and multi-crore signaling systems:", body_style))
    story.append(Paragraph("• <b>Versus CRIS COA / TMS:</b> CRIS tools are transactional logging software built to record train arrivals and track defects *after* the fact. They do not perform mathematical interval collision detection or multi-department shadow bundling. RAILBLOCK *complements* CRIS as an intelligent pre-processing engine.", bullet_style))
    story.append(Paragraph("• <b>Versus IBM Maximo / SAP PM:</b> Enterprise Asset Management tools manage physical spare parts and equipment work orders, with zero awareness of train timetables, headways, or active corridor collisions.", bullet_style))
    story.append(Paragraph("• <b>Versus Siemens / Alstom Global TMS:</b> Foreign TMS suites cost ₹50+ Crores per line and require replacing wayside signaling hardware. RAILBLOCK is a lightweight, non-intrusive software layer deploying in < 30 days.", bullet_style))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>The 3-Pillar Defensive Moat:</b>", h2_style))
    story.append(Paragraph("1. <b>Indian Railways Regulatory RAG:</b> Pre-indexed G&SR, ACTM, IRPWM, and BWM regulatory rules preventing generic AI hallucinations.", bullet_style))
    story.append(Paragraph("2. <b>The Fail-Safe Governance Invariant:</b> The unbreachable architectural separation of optimization from digital controller sign-off eliminates safety liability.", bullet_style))
    story.append(Paragraph("3. <b>Institutional Switching Costs:</b> Once embedded in 24x7 control room operations with cryptographic audit records, replacement barriers are virtually insurmountable.", bullet_style))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 9: ROADMAP & FOUNDER ACTION CHECKLIST
    # =========================================================================
    story.append(Paragraph("9. 36-Month Commercial Roadmap & Founder Action Plan", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=border_col, spaceAfter=8))
    
    roadmap_data = [
        [Paragraph("<b>Time Horizon</b>", tbl_header_style), Paragraph("<b>Key Strategic Milestones</b>", tbl_header_style), Paragraph("<b>Target Revenue / Metric</b>", tbl_header_style)],
        [
            Paragraph("<b>Months 0 to 3</b><br/>(Hardening & PoV)", tbl_cell_bold),
            Paragraph("• Package air-gapped on-premise Docker installer.<br/>• Deliver live demos to Northern Railway (Delhi Division).<br/>• Secure written approval for 60-day parallel shadow trial.", tbl_cell_style),
            Paragraph("Pre-Seed Incorporation<br/>Target: 1 Pilot LOI", tbl_cell_style)
        ],
        [
            Paragraph("<b>Months 3 to 6</b><br/>(Pilot & Compliance)", tbl_cell_bold),
            Paragraph("• Run 60 days of shadow scheduling alongside manual registers.<br/>• Compile joint audit report co-signed by Sr. DOM.<br/>• Obtain CERT-In cybersecurity certification & GeM listing.", tbl_cell_style),
            Paragraph("Pilot Conversion<br/>Target: ₹8.5L Pilot PoV", tbl_cell_style)
        ],
        [
            Paragraph("<b>Months 6 to 12</b><br/>(Commercial Launch)", tbl_cell_bold),
            Paragraph("• Convert Delhi Division to first full paid contract (₹60L TCV).<br/>• Land 2nd contract in Prayagraj Division (North Central Railway).<br/>• Integrate staging database ETL adapters for CRIS COA/TMS.", tbl_cell_style),
            Paragraph("<b>₹1.20 Crores Revenue</b><br/>2 Paid Divisions", tbl_cell_style)
        ],
        [
            Paragraph("<b>Months 12 to 24</b><br/>(Zonal Expansion)", tbl_cell_bold),
            Paragraph("• Scale across 8 divisions (Northern & Western Railways).<br/>• Land first secondary sector customer: Delhi Metro (DMRC).<br/>• Reach operational EBITDA cash-flow breakeven (Month 16).", tbl_cell_style),
            Paragraph("<b>₹5.13 Crores Revenue</b><br/>9 Total Customers", tbl_cell_style)
        ],
        [
            Paragraph("<b>Months 24 to 36</b><br/>(National Scale)", tbl_cell_bold),
            Paragraph("• Scale to 22 IR divisions + DFCCIL Western Corridor.<br/>• Institutionalize 3 Zonal Enterprise Multi-Year Rate Contracts.<br/>• Initiate OEM bundling talks with Siemens and L&T Railway SBG.", tbl_cell_style),
            Paragraph("<b>₹15.10 Crores Revenue</b><br/>51.3% EBITDA Margin", tbl_cell_style)
        ]
    ]
    t_road = Table(roadmap_data, colWidths=[110, 275, 130])
    t_road.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), secondary),
        ('BOX', (0,0), (-1,-1), 1, border_col),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_col),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_road)
    story.append(Spacer(1, 14))

    story.append(Paragraph("<b>The Founder Action Checklist (Immediate Priorities):</b>", h2_style))
    story.append(Paragraph("• <b>Next 7 Days:</b> Package self-contained air-gapped Docker installer and prepare a 10-slide operational deck tailored for Senior Divisional Operating Managers (Sr. DOM / Planning).", bullet_style))
    story.append(Paragraph("• <b>Next 30 Days:</b> Conduct hands-on technical demo in Delhi Division Control Office; secure formal sign-off for zero-cost 60-day shadow pilot.", bullet_style))
    story.append(Paragraph("• <b>Next 90 Days:</b> Execute 60 days of shadow scheduling, compile joint audit report co-signed by Sr. DOM, and submit GeM vendor registration.", bullet_style))
    story.append(Paragraph("• <b>Next 6 Months:</b> Secure first commercial purchase order (₹60L TCV), complete CERT-In penetration testing, and raise ₹1.5 Cr Seed round.", bullet_style))
    story.append(Spacer(1, 15))

    # Signature Block
    sig_data = [
        [Paragraph("<b>Prepared By:</b>", tbl_cell_bold), Paragraph("<b>Endorsed By Strategic Advisory:</b>", tbl_cell_bold)],
        [Paragraph("Founder & Systems Architect<br/>RailBlock Technologies Private Limited", tbl_cell_style), Paragraph("Senior Railway Operations Advisor<br/>Former Senior Divisional Operating Manager (Sr. DOM)", tbl_cell_style)]
    ]
    t_sig = Table(sig_data, colWidths=[255, 260])
    t_sig.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), light_bg),
        ('BOX', (0,0), (-1,-1), 1, border_col),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_sig)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated {filename} ({os.path.getsize(filename)} bytes)")

if __name__ == "__main__":
    out_file = sys.argv[1] if len(sys.argv) > 1 else "RAILBLOCK_COMPLETE_BUSINESS_PLAN.pdf"
    build_pdf(out_file)
