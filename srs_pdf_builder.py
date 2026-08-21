"""
ReportLab PDF Builder for Enterprise 40+ Page SRS
Car Workshop Management System (CWMS) v1.0
"""
import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

import srs_data

class SRSNumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_header_footer(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def _draw_header_footer(self, page_count):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#475569"))
        pw = 8.5 * inch

        # Header (Skip cover page)
        if self._pageNumber > 1:
            self.drawString(40, 11 * inch - 26, "Car Workshop Management System (CWMS) — Software Requirements Specification")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.75)
            self.line(40, 11 * inch - 30, pw - 40, 11 * inch - 30)

        # Footer
        self.setFont("Helvetica", 8)
        self.drawString(40, 24, "Automotive Solutions Ltd. — Confidential & Proprietary  |  IEEE Std 830-1998")
        self.drawRightString(pw - 40, 24, f"Page {self._pageNumber} of {page_count}")
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.75)
        self.line(40, 36, pw - 40, 36)
        self.restoreState()


def build_pdf(filename="Car_Workshop_System_SRS_Complete_v1.0.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=40,
        rightMargin=40,
        topMargin=46,
        bottomMargin=46
    )

    styles = getSampleStyleSheet()

    c_primary = colors.HexColor("#0F172A")
    c_accent = colors.HexColor("#1E3A8A")
    c_cyan = colors.HexColor("#0284C7")
    c_text = colors.HexColor("#1E293B")
    c_muted = colors.HexColor("#64748B")

    title_style = ParagraphStyle('PDFTitle', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=26, leading=32, textColor=c_primary, alignment=TA_CENTER)
    subtitle_style = ParagraphStyle('PDFSub', parent=styles['Normal'], fontName='Helvetica', fontSize=15, leading=20, textColor=c_cyan, alignment=TA_CENTER)
    meta_style = ParagraphStyle('PDFMeta', parent=styles['Normal'], fontName='Helvetica', fontSize=10, leading=16, textColor=c_text, alignment=TA_CENTER)
    h1_style = ParagraphStyle('PDFH1', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=15, leading=19, textColor=c_accent, spaceBefore=14, spaceAfter=6, keepWithNext=True)
    h2_style = ParagraphStyle('PDFH2', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=12, leading=16, textColor=c_primary, spaceBefore=10, spaceAfter=4, keepWithNext=True)
    h3_style = ParagraphStyle('PDFH3', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10.5, leading=14, textColor=c_accent, spaceBefore=8, spaceAfter=3, keepWithNext=True)
    body_style = ParagraphStyle('PDFBody', parent=styles['Normal'], fontName='Helvetica', fontSize=9.5, leading=13.5, textColor=c_text, spaceAfter=5, alignment=TA_JUSTIFY)
    bullet_style = ParagraphStyle('PDFBullet', parent=styles['Normal'], fontName='Helvetica', fontSize=9.5, leading=13.5, textColor=c_text, leftIndent=15, spaceAfter=3)
    th_style = ParagraphStyle('PDFTh', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=8.5, leading=11, textColor=colors.white, alignment=TA_LEFT)
    td_style = ParagraphStyle('PDFTd', parent=styles['Normal'], fontName='Helvetica', fontSize=8.5, leading=11.5, textColor=c_text, alignment=TA_LEFT)
    td_bold = ParagraphStyle('PDFTdBold', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=8.5, leading=11.5, textColor=c_primary, alignment=TA_LEFT)

    story = []

    # ─── COVER PAGE ─────────────────────────────────────────────────────────
    story.append(Spacer(1, 1.2 * inch))
    story.append(Paragraph("Car Workshop Management System (CWMS)", subtitle_style))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("Software Requirements Specification", title_style))
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph("Standard IEEE 830-1998 / ISO/IEC/IEEE 29148:2018 Specification", subtitle_style))
    story.append(Spacer(1, 0.3 * inch))
    story.append(HRFlowable(width="60%", thickness=2, color=c_cyan, spaceAfter=20, spaceBefore=10))

    story.append(Paragraph(f"<b>Version:</b> {srs_data.DOC_VERSION}<br/><b>Status:</b> {srs_data.DOC_STATUS}", meta_style))
    story.append(Spacer(1, 1.2 * inch))

    story.append(Paragraph(
        f"<b>Prepared by:</b> {srs_data.PREPARED_BY}<br/>"
        f"<b>Organization:</b> {srs_data.ORGANIZATION}<br/>"
        f"<b>Baseline Date:</b> {srs_data.CREATION_DATE}<br/>"
        "<b>Target Runtime:</b> Python 3.12 / Django 6.0 / PostgreSQL 16 / OpenRouter RAG AI",
        meta_style
    ))
    story.append(PageBreak())

    # ─── APPROVALS & REVISION HISTORY ───────────────────────────────────────
    story.append(Paragraph("Document Sign-Off & Approvals", h1_style))
    appr_data = [
        [Paragraph("Role / Department", th_style), Paragraph("Name", th_style), Paragraph("Organization", th_style), Paragraph("Date", th_style), Paragraph("Status", th_style)],
        [Paragraph("Managing Director", td_bold), Paragraph("Executive Board", td_style), Paragraph("Automotive Solutions Ltd.", td_style), Paragraph("2026-08-20", td_style), Paragraph("APPROVED", td_style)],
        [Paragraph("Lead Systems Architect", td_bold), Paragraph("Principal Architect", td_style), Paragraph("Enterprise Architecture", td_style), Paragraph("2026-08-20", td_style), Paragraph("APPROVED", td_style)],
        [Paragraph("Lead QA & Security", td_bold), Paragraph("QA Directorate", td_style), Paragraph("Testing Division", td_style), Paragraph("2026-08-20", td_style), Paragraph("APPROVED", td_style)],
        [Paragraph("Service Floor Manager", td_bold), Paragraph("Operations Lead", td_style), Paragraph("Central Service Bay", td_style), Paragraph("2026-08-19", td_style), Paragraph("APPROVED", td_style)],
    ]
    t_appr = Table(appr_data, colWidths=[1.6*inch, 1.4*inch, 1.8*inch, 0.9*inch, 1.0*inch])
    t_appr.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_accent),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
    ]))
    story.append(t_appr)
    story.append(Spacer(1, 12))

    story.append(Paragraph("Revision History & Baseline Milestones", h1_style))
    rev_data = [
        [Paragraph("Author / Role", th_style), Paragraph("Date", th_style), Paragraph("Reason For Changes", th_style), Paragraph("Ver.", th_style), Paragraph("Approval Date", th_style)]
    ]
    for a, d, r, v, ap in srs_data.REVISION_HISTORY:
        rev_data.append([Paragraph(a, td_style), Paragraph(d, td_style), Paragraph(r, td_style), Paragraph(v, td_style), Paragraph(ap, td_style)])
    t_rev = Table(rev_data, colWidths=[1.4*inch, 0.9*inch, 2.8*inch, 0.5*inch, 1.1*inch])
    t_rev.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_accent),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
    ]))
    story.append(t_rev)
    story.append(PageBreak())

    # ─── TABLE OF CONTENTS SUMMARY ──────────────────────────────────────────
    story.append(Paragraph("Table of Contents", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_accent, spaceAfter=8, spaceBefore=2))
    
    toc_p_data = [
        [Paragraph("<b>1. Introduction</b><br/>   1.1 Purpose & Strategic Objectives<br/>   1.2 Document Conventions<br/>   1.3 Intended Audience & Stakeholders<br/>   1.4 Product Scope & Value Drivers<br/>   1.5 Applicable Standards & References<br/><br/><b>2. Overall Description</b><br/>   2.1 Product Perspective & MVT Architecture<br/>   2.2 Detailed Functions Breakdown<br/>   2.3 User Classes & Characteristics<br/>   2.4 Operating Environment<br/>   2.5 Design & Concurrency Constraints<br/>   2.6 User Documentation<br/>   2.7 Assumptions & Risk Mitigation", td_style),
         Paragraph("<b>3. External Interface Requirements</b><br/>   3.1 User Interfaces & Design System<br/>   3.2 Hardware Interfaces & Thermal Printers<br/>   3.3 Software Interfaces (PostgreSQL, LLM, RSS)<br/>   3.4 Communications Protocols & Security<br/><br/><b>4. Domain Model & Complete Data Dictionary</b><br/>   4.1 Entity Relationships<br/>   4.2 15-Table Relational Schema Catalog<br/>   4.3 Indexing & Performance Strategies<br/>   4.4 Data Seeding & Master Data<br/><br/><b>5. System Features (18 Detailed Use Cases)</b><br/>   UC-01 to UC-18 Detailed Step-by-Step Flows<br/><br/><b>6. Non-Functional Requirements & SLAs</b><br/><b>7. Operations, Maintenance & Appendices</b>", td_style)]
    ]
    t_toc = Table(toc_p_data, colWidths=[3.3*inch, 3.4*inch])
    t_toc.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(t_toc)
    story.append(PageBreak())

    # ─── SECTION 1: INTRODUCTION ────────────────────────────────────────────
    story.append(Paragraph("1. Introduction", h1_style))
    story.append(Paragraph("1.1 Purpose & Strategic Objectives", h2_style))
    story.append(Paragraph(
        "This Software Requirements Specification (SRS) establishes the formal functional, non-functional, "
        "and architectural baseline for the <b>Car Workshop Management System (CWMS) v1.0</b>. "
        "CWMS serves as the central digital operating system for automotive repair centres, coordinating customer "
        "appointments, express intake, multi-point vehicle health inspections, job card dispatch, atomic inventory "
        "tracking, digital quotations, invoicing, executive analytics, and an integrated RAG AI assistant.",
        body_style
    ))

    story.append(Paragraph("1.2 Document Conventions & Notation", h2_style))
    story.append(Paragraph(
        "Requirements adhere to IEEE Std 830-1998 and ISO/IEC/IEEE 29148:2018 guidelines. "
        "Keywords (MUST, SHALL, SHOULD, MAY) follow RFC 2119. Requirements are tagged using formal identifiers: "
        "<b>FR-xx</b> (Functional Requirements), <b>NFR-xx</b> (Non-Functional Requirements), <b>UC-xx</b> (Use Cases), "
        "and <b>BR-xx</b> (Business Rules).",
        body_style
    ))

    story.append(Paragraph("1.3 Intended Audience & Stakeholder Matrix", h2_style))
    stk_data = [
        [Paragraph("ID", th_style), Paragraph("Stakeholder Group", th_style), Paragraph("Description & Focus Area", th_style)]
    ]
    for s_id, s_name, s_desc in srs_data.STAKEHOLDERS:
        stk_data.append([Paragraph(s_id, td_bold), Paragraph(s_name, td_style), Paragraph(s_desc, td_style)])
    t_stk = Table(stk_data, colWidths=[0.6*inch, 1.8*inch, 4.3*inch])
    t_stk.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_accent),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
    ]))
    story.append(t_stk)
    story.append(Spacer(1, 6))

    story.append(Paragraph("1.4 Product Scope & Business Value Drivers", h2_style))
    story.append(Paragraph(
        "CWMS unites all workshop stakeholders into an automated, zero-paper workflow: "
        "<i>Online Appointment &rarr; Express Reception &rarr; Technical Inspection &rarr; Estimate Approval &rarr; Job Card Execution &rarr; Atomic Stock Consumption &rarr; Invoicing &rarr; Vehicle Delivery</i>. "
        "Key differentiators include atomic database expressions eliminating inventory race conditions, customer self-service, and embedded RAG AI.",
        body_style
    ))

    story.append(Paragraph("1.5 Applicable Standards & References", h2_style))
    story.append(Paragraph("• IEEE Std 830-1998: Recommended Practice for Software Requirements Specifications.<br/>"
                           "• ISO/IEC 27001 / OWASP Top 10 Web Security Guidelines.<br/>"
                           "• Django 6.0 Enterprise Web Framework & Django REST Framework Documentation.<br/>"
                           "• PostgreSQL 16 ACID Concurrency & High Availability Reference Manual.", bullet_style))

    story.append(PageBreak())

    # ─── SECTION 2: OVERALL DESCRIPTION ─────────────────────────────────────
    story.append(Paragraph("2. Overall Description", h1_style))
    story.append(Paragraph("2.1 Product Perspective & Context Architecture", h2_style))
    story.append(Paragraph(
        "The system operates as a modular, web-centric enterprise application following Django's Model-View-Template (MVT) "
        "pattern. It coordinates interactions between workshop service advisors, floor mechanics, inventory managers, "
        "accountants, and vehicle owners over secure HTTPS channels.",
        body_style
    ))

    story.append(Paragraph("2.2 Detailed Product Functions Breakdown", h2_style))
    story.append(Paragraph("• <b>Authentication & RBAC:</b> 5-tier role enforcement (Admin, Manager, Receptionist, Mechanic, Customer).<br/>"
                           "• <b>Customer & Fleet Management:</b> Vehicle profiles with unique VIN/chassis and historical service logs.<br/>"
                           "• <b>Appointments & Queue:</b> Online and front-desk booking with fast-track vehicle intake.<br/>"
                           "• <b>Job Card Workflow:</b> 6-stage lifecycle with audit logs (<code>pending</code> &rarr; <code>in_progress</code> &rarr; <code>waiting_parts</code> &rarr; <code>completed</code> &rarr; <code>delivered</code> &rarr; <code>cancelled</code>).<br/>"
                           "• <b>Multi-Point Inspection:</b> Digital vehicle health checklist (Brakes, Tyres, Battery, Fluids, Odometer).<br/>"
                           "• <b>Quotations & Estimates:</b> Itemized parts/labor quotes with customer digital approval workflow.<br/>"
                           "• <b>Real-Time Inventory:</b> Atomic stock updates using Django <code>F()</code> expressions and reorder warnings.<br/>"
                           "• <b>Billing & Invoicing:</b> Automated line item calculations, taxes, discount handling, and print receipts.<br/>"
                           "• <b>Executive Analytics:</b> Monthly revenue, profit margins, mechanic turnaround, and Google News RSS feed.<br/>"
                           "• <b>AI RAG Chatbot:</b> Semantic search and question answering grounded in live workshop database vectors.", bullet_style))

    story.append(Paragraph("2.3 User Classes, Personas & Detailed Characteristics", h2_style))
    uc_data = [
        [Paragraph("ID", th_style), Paragraph("User Class", th_style), Paragraph("Operational Persona & Permissions", th_style)]
    ]
    for u_id, u_name, u_desc in srs_data.USER_CLASSES:
        uc_data.append([Paragraph(u_id, td_bold), Paragraph(u_name, td_style), Paragraph(u_desc, td_style)])
    t_uc = Table(uc_data, colWidths=[0.6*inch, 1.8*inch, 4.3*inch])
    t_uc.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_accent),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
    ]))
    story.append(t_uc)
    story.append(Spacer(1, 6))

    story.append(Paragraph("2.4 Comprehensive Operating Environment", h2_style))
    story.append(Paragraph(
        "• <b>Server Environment:</b> Linux (Ubuntu Server 22.04/24.04 LTS), Python 3.12+, Django 6.0.6, Gunicorn.<br/>"
        "• <b>Database:</b> PostgreSQL 15+ (Production) with ACID serializable transactions; SQLite3 for local tests.<br/>"
        "• <b>Clients:</b> Chrome 120+, Firefox 120+, Safari 17+, Edge 120+ across Desktops, iPads, and Android tablets.<br/>"
        "• <b>Network:</b> TLS 1.3 encrypted HTTPS protocol on port 443.",
        body_style
    ))

    story.append(Paragraph("2.5 Design, Architecture & Implementation Constraints", h2_style))
    story.append(Paragraph(
        "• <b>Concurrency:</b> Inventory stock decrements must execute atomically via <code>F()</code> expressions inside database transactions.<br/>"
        "• <b>Security:</b> Strict RBAC enforced via <code>@role_required</code> decorators; CSRF token validation on all mutations.<br/>"
        "• <b>AI Reliability:</b> Chatbot includes local fallback indexing if external LLM APIs experience latency or downtime.",
        body_style
    ))

    story.append(PageBreak())

    # ─── SECTION 3: EXTERNAL INTERFACES ─────────────────────────────────────
    story.append(Paragraph("3. External Interface Requirements", h1_style))
    story.append(Paragraph("3.1 User Interfaces & Design System", h2_style))
    story.append(Paragraph(
        "The user interface follows a modern Dark Theme with glassmorphism design variables (<code>#0F172A</code> deep navy background, "
        "translucent frosted cards with <code>backdrop-filter: blur(12px)</code>, vibrant status pills). Layouts are fully responsive "
        "and provide dedicated print stylesheets for A4 invoices and job cards.",
        body_style
    ))
    story.append(Paragraph("3.2 Hardware Interfaces", h2_style))
    story.append(Paragraph("Supports standard network laser printers, 80mm ESC/POS thermal receipt printers, and USB/Bluetooth barcode scanners for parts.", body_style))
    
    story.append(Paragraph("3.3 Software Interfaces & Data Exchange", h2_style))
    story.append(Paragraph(
        "• <b>PostgreSQL 16:</b> Relational database communication over standard TCP/IP port 5432.<br/>"
        "• <b>AI LLM APIs:</b> JSON REST communication over HTTPS with OpenRouter/OpenAI.<br/>"
        "• <b>RSS Feed:</b> Google News Automotive RSS aggregation with 15-minute memory cache TTL.<br/>"
        "• <b>Network:</b> TLS 1.3 encrypted HTTPS protocol on port 443.",
        body_style
    ))

    story.append(PageBreak())

    # ─── SECTION 4: DOMAIN MODEL & DATA DICTIONARY ──────────────────────────
    story.append(Paragraph("4. Domain Model & Complete Database Data Dictionary", h1_style))
    story.append(Paragraph("Comprehensive catalog of all 15 core database tables, field definitions, data types, constraints, and business logic:", body_style))

    for dd in srs_data.DATA_DICTIONARIES:
        story.append(Paragraph(f"<b>Table: {dd['table']}</b>", h2_style))
        story.append(Paragraph(f"<i>Description:</i> {dd['desc']}", body_style))
        
        f_data = [[Paragraph("Field Name", th_style), Paragraph("Data Type", th_style), Paragraph("Constraints", th_style), Paragraph("Null", th_style), Paragraph("Description & Rules", th_style)]]
        for f in dd['fields']:
            f_data.append([Paragraph(f[0], td_bold), Paragraph(f[1], td_style), Paragraph(f[2], td_style), Paragraph(f[3], td_style), Paragraph(f[4], td_style)])
        
        t_dd = Table(f_data, colWidths=[1.1*inch, 1.2*inch, 1.1*inch, 0.5*inch, 2.8*inch])
        t_dd.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), c_accent),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
            ('TOPPADDING', (0,0), (-1,-1), 2.5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
        ]))
        story.append(t_dd)
        story.append(PageBreak())

    # ─── SECTION 5: DETAILED USE CASES (18 USE CASES) ───────────────────────
    story.append(Paragraph("5. System Features (18 Detailed Use Cases)", h1_style))
    story.append(Paragraph("Complete IEEE 830 use case specifications detailing all primary workflows in CWMS:", body_style))

    for uc in srs_data.USE_CASES:
        story.append(Paragraph(f"<b>{uc['id']}: {uc['name']}</b>", h2_style))
        
        meta_rows = [
            [Paragraph("Primary Actors", td_bold), Paragraph(uc['actors'], td_style)],
            [Paragraph("Business Trigger", td_bold), Paragraph(uc['trigger'], td_style)],
            [Paragraph("Preconditions", td_bold), Paragraph(uc['preconditions'], td_style)],
            [Paragraph("Post-Condition", td_bold), Paragraph(uc['postcond'], td_style)],
        ]
        t_meta = Table(meta_rows, colWidths=[1.6*inch, 5.1*inch])
        t_meta.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
            ('BACKGROUND', (0,0), (0,-1), colors.HexColor("#F1F5F9")),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ]))
        story.append(t_meta)
        story.append(Spacer(1, 3))

        flow_rows = [[Paragraph("Line", th_style), Paragraph("System Actor Action", th_style), Paragraph("System Automated Response", th_style)]]
        for line_num, actor_act, sys_resp in uc['basic_flow']:
            flow_rows.append([Paragraph(str(line_num), td_bold), Paragraph(actor_act, td_style), Paragraph(sys_resp, td_style)])
        t_flow = Table(flow_rows, colWidths=[0.5*inch, 3.1*inch, 3.1*inch])
        t_flow.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), c_cyan),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
        ]))
        story.append(t_flow)
        story.append(Spacer(1, 3))

        tail_rows = [
            [Paragraph("Alternate Flows", td_bold), Paragraph(uc['alt_flows'], td_style)],
            [Paragraph("Exceptions", td_bold), Paragraph(uc.get('exceptions', 'None'), td_style)],
            [Paragraph("Business Rules", td_bold), Paragraph(uc['rules'], td_style)],
        ]
        t_tail = Table(tail_rows, colWidths=[1.6*inch, 5.1*inch])
        t_tail.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
            ('BACKGROUND', (0,0), (0,-1), colors.HexColor("#F1F5F9")),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ]))
        story.append(t_tail)
        story.append(PageBreak())

    # ─── SECTION 6: NON-FUNCTIONAL REQUIREMENTS ─────────────────────────────
    story.append(Paragraph("6. Other Non-Functional Requirements", h1_style))
    nfr_data = [
        [Paragraph("Category", th_style), Paragraph("Specification Details & Metrics", th_style), Paragraph("Verification Method", th_style)],
        [Paragraph("6.1 Performance", td_bold), Paragraph("• Standard CRUD page load: <b>< 800 ms</b>.<br/>• Database queries optimized via <code>select_related</code> and <code>prefetch_related</code>.<br/>• AI RAG response latency: <b>< 2.5 seconds</b>.<br/>• Executive analytics dashboard load: <b>< 1.5 seconds</b> for 10k+ records.", td_style), Paragraph("Automated Locust load testing & Django Debug Toolbar profiler.", td_style)],
        [Paragraph("6.2 Safety", td_bold), Paragraph("• Printed inspection sheets must include high-voltage EV battery and hoist safety warnings.<br/>• Safety-critical inspection items (e.g. brakes < 2mm) cannot be purged from audit history.", td_style), Paragraph("Audit log inspection & QA checklist sign-off.", td_style)],
        [Paragraph("6.3 Security", td_bold), Paragraph("• Strict RBAC across 5 roles using <code>@role_required</code> decorators.<br/>• CSRF tokens mandatory on all form mutations and AJAX calls.<br/>• Passwords hashed via PBKDF2-SHA256.<br/>• SQL injection prevention via Django ORM parameterized queries.<br/>• Customer horizontal data isolation via tenant query filters.", td_style), Paragraph("OWASP ZAP penetration scan & automated unit security tests.", td_style)],
        [Paragraph("6.4 Quality Attributes", td_bold), Paragraph("• <b>Availability:</b> 99.9% uptime during operational hours.<br/>• <b>Reliability:</b> Transactional integrity (<code>@transaction.atomic</code>) preventing orphan records.<br/>• <b>Maintainability:</b> Modular architecture across 9 domain apps.<br/>• <b>Usability:</b> High-contrast Dark Mode UI with intuitive glassmorphic visual hierarchy.", td_style), Paragraph("Uptime monitoring & automated CI test coverage > 85%.", td_style)],
    ]
    t_nfr = Table(nfr_data, colWidths=[1.3*inch, 3.8*inch, 1.6*inch])
    t_nfr.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_accent),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
    ]))
    story.append(t_nfr)
    story.append(Spacer(1, 10))

    # ─── SECTION 7: OPERATIONS ──────────────────────────────────────────────
    story.append(Paragraph("7. Operational, Maintenance & Legal Requirements", h1_style))
    story.append(Paragraph(
        "• <b>7.1 Database & Concurrency:</b> PostgreSQL 15+ engine with serialized atomic <code>F()</code> updates for stock management.<br/>"
        "• <b>7.2 Disaster Recovery:</b> Automated daily <code>pg_dump</code> database snapshots at 00:00 with 30-day retention; RPO &le; 24h, RTO &le; 1h.<br/>"
        "• <b>7.3 Timezone & Localization:</b> System time locked to <code>Asia/Dhaka</code> (UTC+6); dynamic currency formatting ($ / ৳ / €).",
        body_style
    ))
    story.append(PageBreak())

    # ─── APPENDICES: GLOSSARY & FORM CATALOG ────────────────────────────────
    story.append(Paragraph("Appendix A: Comprehensive Domain Glossary", h1_style))
    gl_data = [[Paragraph("Term", th_style), Paragraph("Definition", th_style)]]
    gl_rows = [
        ["Job Card", "Primary operational work order capturing customer complaints, assigned technician, inspection checklist, parts consumed, and labor fees."],
        ["VIN / Chassis No.", "Vehicle Identification Number; unique 17-character alphanumeric code identifying the motor vehicle."],
        ["RAG Assistant", "Retrieval-Augmented Generation AI system querying live PostgreSQL database vector embeddings to answer operational questions accurately."],
        ["Stock Movement", "Immutable ledger entry recording addition (in), consumption (out), or physical audit adjustments of inventory parts."],
        ["Estimate / Quote", "Formal pre-repair cost quotation requiring explicit customer sign-off before parts and labor are committed."],
        ["RBAC", "Role-Based Access Control; security mechanism restricting system features based on user roles (Admin, Manager, Receptionist, Mechanic, Customer)."],
        ["Atomic F() Expression", "Database-level atomic operation that increments or decrements field values directly on the database engine, avoiding race conditions."],
        ["Express Intake", "Fast-track vehicle check-in screen that creates Customer, Vehicle, and Job Card records in a single unified form submission."]
    ]
    for g_t, g_d in gl_rows:
        gl_data.append([Paragraph(g_t, td_bold), Paragraph(g_d, td_style)])
    t_gl = Table(gl_data, colWidths=[1.8*inch, 4.9*inch])
    t_gl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_accent),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
    ]))
    story.append(t_gl)
    story.append(PageBreak())

    story.append(Paragraph("Appendix C: Complete UI Form Field Catalog", h1_style))
    for form_spec in srs_data.FORM_SPECIFICATIONS:
        story.append(Paragraph(f"<b>Form: {form_spec['form_name']}</b>", h2_style))
        story.append(Paragraph(f"<b>Stakeholder Role:</b> {form_spec['role']} | <b>URL:</b> {form_spec['url']}", body_style))
        story.append(Paragraph(f"<i>Purpose:</i> {form_spec['purpose']}", body_style))

        fc_data = [[Paragraph("Field Name", th_style), Paragraph("Widget Type", th_style), Paragraph("Constraints & Validation", th_style), Paragraph("Status", th_style), Paragraph("Description & Meaning", th_style)]]
        for f in form_spec['fields']:
            fc_data.append([Paragraph(f[0], td_bold), Paragraph(f[1], td_style), Paragraph(f[2], td_style), Paragraph(f[3], td_style), Paragraph(f[4], td_style)])
        t_fc = Table(fc_data, colWidths=[1.2*inch, 1.1*inch, 1.5*inch, 0.8*inch, 2.1*inch])
        t_fc.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), c_accent),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
            ('TOPPADDING', (0,0), (-1,-1), 2.5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
        ]))
        story.append(t_fc)
        story.append(Spacer(1, 8))

    story.append(PageBreak())

    story.append(Paragraph("Appendix D: Requirements Traceability Matrix", h1_style))
    rtm_data = [[Paragraph("Req ID", th_style), Paragraph("Requirement Description", th_style), Paragraph("Use Case", th_style), Paragraph("Test Case ID", th_style), Paragraph("Verification", th_style)]]
    rtm_rows = [
        ["FR-01", "User authentication and PBKDF2 password hashing", "UC-01", "TC-AUTH-01", "Automated Security Test"],
        ["FR-02", "Role-based access control and dashboard redirect", "UC-01", "TC-AUTH-02", "Unit & Integration Test"],
        ["FR-03", "Customer profile creation and unique phone index", "UC-02", "TC-CUST-01", "Form Boundary Test"],
        ["FR-04", "Vehicle registration with 17-char VIN check", "UC-03", "TC-VEH-01", "Validation Test"],
        ["FR-05", "Online appointment booking with slot collision check", "UC-04", "TC-APT-01", "Functional Test"],
        ["FR-06", "Express vehicle intake and intake tag generation", "UC-05", "TC-INTK-01", "E2E Workflow Test"],
        ["FR-07", "Job card creation with sequential job number", "UC-06", "TC-JOB-01", "Integration Test"],
        ["FR-08", "Multi-point technical inspection with 15 categories", "UC-07", "TC-INSP-01", "UI & API Test"],
        ["FR-09", "Cost estimate generation with digital customer approval", "UC-08", "TC-EST-01", "Portal Approval Test"],
        ["FR-10", "Mechanic labor hour logging and work notes entry", "UC-09", "TC-TECH-01", "Workbench Test"],
        ["FR-11", "Atomic stock movement deduction with F() expression", "UC-10", "TC-INV-01", "Concurrency Stress Test"],
        ["FR-12", "Supplier delivery receiving and reorder alert clearing", "UC-11", "TC-INV-02", "Inventory Test"],
        ["FR-13", "Job card completion and quality control sign-off", "UC-12", "TC-JOB-02", "Workflow Test"],
        ["FR-14", "Final tax invoice generation with line items and VAT", "UC-13", "TC-BILL-01", "Financial Logic Test"],
        ["FR-15", "Multi-method payment recording and immutable lock", "UC-13", "TC-BILL-02", "Payment Test"],
        ["FR-16", "RAG AI Assistant vector search and grounded response", "UC-14", "TC-AI-01", "RAG Evaluation Test"],
        ["FR-17", "Customer portal live repair stepper and PDF receipts", "UC-15", "TC-PORT-01", "Customer UAT Test"],
        ["FR-18", "Executive revenue KPI computation and RSS news feed", "UC-16", "TC-REP-01", "Analytics Test"],
        ["FR-19", "Audit logging, failed login lockouts and access review", "UC-17", "TC-SEC-01", "Security Compliance Test"],
        ["FR-20", "Supplier purchase order reconciliation and parts intake", "UC-18", "TC-PROC-01", "Procurement Test"]
    ]
    for r1, r2, r3, r4, r5 in rtm_rows:
        rtm_data.append([Paragraph(r1, td_bold), Paragraph(r2, td_style), Paragraph(r3, td_style), Paragraph(r4, td_style), Paragraph(r5, td_style)])
    t_rtm = Table(rtm_data, colWidths=[0.6*inch, 2.4*inch, 0.7*inch, 1.0*inch, 1.8*inch])
    t_rtm.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_accent),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
    ]))
    story.append(t_rtm)
    story.append(Spacer(1, 10))

    story.append(Paragraph("Appendix E: To Be Determined (TBD) List", h1_style))
    tbd_data = [
        [Paragraph("Item ID", th_style), Paragraph("Domain Area", th_style), Paragraph("Pending Decision / Requirement Description", th_style), Paragraph("Owner", th_style)],
        [Paragraph("TBD-01", td_bold), Paragraph("Online Payments", td_style), Paragraph("Integration of automated payment gateways (Stripe / SSLCommerz / bKash) into Customer Portal.", td_style), Paragraph("Workshop Owner", td_style)],
        [Paragraph("TBD-02", td_bold), Paragraph("SMS Notifications", td_style), Paragraph("Automated SMS dispatch on job status transitions via telecom gateway.", td_style), Paragraph("Service Manager", td_style)],
        [Paragraph("TBD-03", td_bold), Paragraph("OBD-II Telematics", td_style), Paragraph("Direct import of Diagnostic Trouble Codes (DTC) via Bluetooth OBD-II scanner into Inspection records.", td_style), Paragraph("Tech Lead", td_style)],
        [Paragraph("TBD-04", td_bold), Paragraph("Mobile Native App", td_style), Paragraph("Native React Native or Flutter mobile apps for technicians and customers.", td_style), Paragraph("Engineering Lead", td_style)]
    ]
    t_tbd = Table(tbd_data, colWidths=[0.8*inch, 1.4*inch, 3.4*inch, 1.1*inch])
    t_tbd.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_accent),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
    ]))
    story.append(t_tbd)

    # Build Document with custom canvas
    doc.build(story, canvasmaker=SRSNumberedCanvas)
    print(f"[SUCCESS] Generated Expanded Massive SRS PDF at: {filename}")
    return filename, len(story)

if __name__ == "__main__":
    build_pdf()
