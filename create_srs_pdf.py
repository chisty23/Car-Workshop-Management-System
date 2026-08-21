"""
Car Workshop Management System — Software Requirements Specification (SRS) PDF Generator
Generates a formal, comprehensive, professional PDF adhering to IEEE 830 standard and the template structure.
"""
import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

# ─── Numbered Canvas (Header & Footer) ───────────────────────────────────────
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
            self.drawString(40, 11 * inch - 30, "Car Workshop Management System — Software Requirements Specification")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.75)
            self.line(40, 11 * inch - 34, pw - 40, 11 * inch - 34)

        # Footer
        self.setFont("Helvetica", 8)
        self.drawString(40, 30, "Confidential — Automotive Solutions Ltd.")
        self.drawRightString(pw - 40, 30, f"Page {self._pageNumber} of {page_count}")
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.75)
        self.line(40, 42, pw - 40, 42)
        self.restoreState()


def build_srs_pdf(filename="Software_Requirements_Specification_Car_Workshop.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=40,
        rightMargin=40,
        topMargin=46,
        bottomMargin=46
    )

    styles = getSampleStyleSheet()

    # Custom Styles
    c_primary = colors.HexColor("#0F172A")
    c_accent = colors.HexColor("#1E3A8A")
    c_cyan = colors.HexColor("#0284C7")
    c_text = colors.HexColor("#1E293B")
    c_muted = colors.HexColor("#64748B")

    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=28,
        leading=34,
        textColor=c_primary,
        alignment=TA_CENTER
    )
    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=16,
        leading=22,
        textColor=c_cyan,
        alignment=TA_CENTER
    )
    meta_style = ParagraphStyle(
        'CoverMeta',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=16,
        textColor=c_text,
        alignment=TA_CENTER
    )
    h1_style = ParagraphStyle(
        'SRSH1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=19,
        textColor=c_accent,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )
    h2_style = ParagraphStyle(
        'SRSH2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=c_primary,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )
    body_style = ParagraphStyle(
        'SRSBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=c_text,
        spaceAfter=6,
        alignment=TA_JUSTIFY
    )
    bullet_style = ParagraphStyle(
        'SRSBullet',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=c_text,
        leftIndent=15,
        spaceAfter=3
    )
    th_style = ParagraphStyle(
        'SRSTh',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.white,
        alignment=TA_LEFT
    )
    td_style = ParagraphStyle(
        'SRSTd',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=c_text,
        alignment=TA_LEFT
    )
    td_bold = ParagraphStyle(
        'SRSTdBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11.5,
        textColor=c_primary,
        alignment=TA_LEFT
    )

    story = []

    # ─── COVER PAGE ─────────────────────────────────────────────────────────
    story.append(Spacer(1, 1.2 * inch))
    story.append(Paragraph("Car Workshop Management System", subtitle_style))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("Software Requirements Specification", title_style))
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph("Standard IEEE 830 Architecture & Requirements Model", subtitle_style))
    story.append(Spacer(1, 0.4 * inch))
    story.append(HRFlowable(width="60%", thickness=2, color=c_cyan, spaceAfter=25, spaceBefore=10))

    story.append(Paragraph("<b>Version:</b> 1.0<br/><b>Status:</b> Approved Baseline", meta_style))
    story.append(Spacer(1, 1.2 * inch))

    story.append(Paragraph("<b>Prepared by:</b> Requirements Engineering & Architecture Team<br/>"
                           "<b>Role:</b> Systems Analyst & Technical Lead<br/>"
                           "<b>Organization:</b> Automotive Solutions Ltd.<br/>"
                           "<b>Date of SRS Creation:</b> August 20, 2026", meta_style))
    story.append(PageBreak())

    # ─── REVISION HISTORY ───────────────────────────────────────────────────
    story.append(Paragraph("Revision History", h1_style))
    story.append(Spacer(1, 4))
    rev_data = [
        [Paragraph("Name / Role", th_style), Paragraph("Date", th_style), Paragraph("Reason For Changes", th_style), Paragraph("Ver.", th_style), Paragraph("Approval Date", th_style)],
        [Paragraph("Lead Systems Architect", td_style), Paragraph("2026-08-15", td_style), Paragraph("Initial Draft Baseline & Scope Breakdown", td_style), Paragraph("0.1", td_style), Paragraph("2026-08-16", td_style)],
        [Paragraph("BA & Technical Writer", td_style), Paragraph("2026-08-18", td_style), Paragraph("Added Customer Portal, RAG Assistant & Billing Models", td_style), Paragraph("0.9", td_style), Paragraph("2026-08-19", td_style)],
        [Paragraph("QA Lead / Product Owner", td_style), Paragraph("2026-08-20", td_style), Paragraph("Final Validation and Formal Stakeholder Sign-Off", td_style), Paragraph("1.0", td_style), Paragraph("2026-08-20", td_style)],
    ]
    t_rev = Table(rev_data, colWidths=[1.4*inch, 0.9*inch, 2.8*inch, 0.5*inch, 1.1*inch])
    t_rev.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_accent),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
    ]))
    story.append(t_rev)
    story.append(Spacer(1, 14))

    # ─── TABLE OF CONTENTS SUMMARY ──────────────────────────────────────────
    story.append(Paragraph("Table of Contents", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=c_accent, spaceAfter=8, spaceBefore=2))
    
    toc_data = [
        [Paragraph("<b>1. Introduction</b>", td_bold), Paragraph("<b>4. Domain Model</b>", td_bold)],
        [Paragraph("   1.1 Purpose<br/>   1.2 Document Conventions<br/>   1.3 Intended Audience<br/>   1.4 Product Scope<br/>   1.5 References", td_style),
         Paragraph("<b>5. System Features (Use Cases)</b><br/>   5.1 UC-01: Book & Check-In Appointment<br/>   5.2 UC-02: Create & Dispatch Job Card<br/>   5.3 UC-03: Multi-Point Technical Inspection<br/>   5.4 UC-04: Estimate Creation & Customer Approval<br/>   5.5 UC-05: Job Card Execution & Parts Requisition<br/>   5.6 UC-06: Finalize Invoice & Record Payment<br/>   5.7 UC-07: Inventory Stock Movements & Thresholds<br/>   5.8 UC-08: AI RAG Assistant Natural Language Queries<br/>   5.9 UC-09: Customer Portal Vehicle Tracking", td_style)],
        [Paragraph("<b>2. Overall Description</b>", td_bold), Paragraph("<b>6. Other Nonfunctional Requirements</b>", td_bold)],
        [Paragraph("   2.1 Product Perspective<br/>   2.2 Product Functions<br/>   2.3 User Classes & Characteristics<br/>   2.4 Operating Environment<br/>   2.5 Design & Constraints<br/>   2.6 User Documentation<br/>   2.7 Assumptions & Dependencies", td_style),
         Paragraph("   6.1 Performance Requirements<br/>   6.2 Safety Requirements<br/>   6.3 Security Requirements (RBAC, CSRF, XSS)<br/>   6.4 Software Quality Attributes", td_style)],
        [Paragraph("<b>3. External Interface Requirements</b>", td_bold), Paragraph("<b>7. Other Requirements & Appendices</b>", td_bold)],
        [Paragraph("   3.1 User Interfaces<br/>   3.2 Hardware Interfaces<br/>   3.3 Software Interfaces<br/>   3.4 Communications Interfaces", td_style),
         Paragraph("   7.1 Database & Concurrency (ACID, F() locks)<br/>   Appendix A: Glossary<br/>   Appendix B: Analysis Models (State Machines)<br/>   Appendix C: Interface Field Specifications<br/>   Appendix D: To Be Determined (TBD) List", td_style)]
    ]
    t_toc = Table(toc_data, colWidths=[3.3*inch, 3.4*inch])
    t_toc.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(t_toc)
    story.append(PageBreak())

    # ─── 1. INTRODUCTION ────────────────────────────────────────────────────
    story.append(Paragraph("1. Introduction", h1_style))
    story.append(Paragraph("1.1 Purpose", h2_style))
    story.append(Paragraph(
        "This Software Requirements Specification (SRS) establishes the formal functional, non-functional, "
        "and architectural requirements for the <b>Car Workshop Management System (CWMS) v1.0</b>. "
        "The system delivers an integrated operational platform covering vehicle appointment scheduling, "
        "front-desk check-in, technical inspection checklists, work order (job card) execution, atomic spare "
        "parts inventory tracking, customer estimate approvals, invoicing, business intelligence, and an "
        "intelligent Retrieval-Augmented Generation (RAG) assistant.",
        body_style
    ))

    story.append(Paragraph("1.2 Document Conventions", h2_style))
    story.append(Paragraph(
        "Requirements are categorized as Functional (<b>FR-xx</b>) and Non-Functional (<b>NFR-xx</b>). "
        "Use cases are indexed with <b>UC-xx</b>. All critical terminology complies with standard automotive "
        "and software engineering taxonomies.",
        body_style
    ))

    story.append(Paragraph("1.3 Intended Audience and Reading Suggestions", h2_style))
    story.append(Paragraph(
        "This specification is intended for the Workshop Management, Engineering/Development Team, Quality Assurance, "
        "and Business Analysts. Readers should start with Section 2 for high-level context before examining specific "
        "detailed use cases in Section 5.",
        body_style
    ))

    stakeholder_data = [
        [Paragraph("ID", th_style), Paragraph("Stakeholder", th_style), Paragraph("Description & Objectives", th_style)],
        [Paragraph("S-1", td_bold), Paragraph("Workshop Owner / Client", td_style), Paragraph("Validates business alignment, billing models, revenue reporting, and customer satisfaction workflows.", td_style)],
        [Paragraph("S-2", td_bold), Paragraph("Development Team", td_style), Paragraph("Implements data models, MVT views, REST APIs, RBAC rules, atomic F() expressions, and RAG pipelines.", td_style)],
        [Paragraph("S-3", td_bold), Paragraph("QA & Testing Team", td_style), Paragraph("Derives comprehensive test cases, boundary validation suites, and regression scripts from Use Cases.", td_style)],
        [Paragraph("S-4", td_bold), Paragraph("Service Reception / Staff", td_style), Paragraph("Uses standard operating procedures for booking, vehicle check-in, job dispatch, and receipt generation.", td_style)],
        [Paragraph("S-5", td_bold), Paragraph("Vehicle Owner / Customer", td_style), Paragraph("Interacts via Customer Portal for live job tracking, estimate approvals, and invoice downloads.", td_style)],
    ]
    t_stk = Table(stakeholder_data, colWidths=[0.5*inch, 1.8*inch, 4.4*inch])
    t_stk.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_accent),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
    ]))
    story.append(t_stk)
    story.append(Spacer(1, 6))

    story.append(Paragraph("1.4 Product Scope", h2_style))
    story.append(Paragraph(
        "CWMS replaces error-prone paper workflows with an end-to-end digital lifecycle: "
        "<i>Appointment Booking &rarr; Check-In &rarr; Inspection &rarr; Estimate Approval &rarr; Job Card Execution &rarr; Inventory Deduction &rarr; Invoicing &rarr; Delivery</i>. "
        "Key differentiators include atomic inventory locks preventing race conditions, a dedicated Customer Portal, and an AI RAG Assistant.",
        body_style
    ))

    story.append(Paragraph("1.5 References", h2_style))
    story.append(Paragraph("• IEEE Std 830-1998: Recommended Practice for Software Requirements Specifications.<br/>"
                           "• Django 6.0 Enterprise Architecture & Security Documentation.<br/>"
                           "• PostgreSQL 16 ACID Transaction & Concurrency Standards.<br/>"
                           "• OpenRouter / OpenAI Vector Embeddings and RAG Architecture Guidelines.", bullet_style))

    story.append(PageBreak())

    # ─── 2. OVERALL DESCRIPTION ─────────────────────────────────────────────
    story.append(Paragraph("2. Overall Description", h1_style))
    story.append(Paragraph("2.1 Product Perspective", h2_style))
    story.append(Paragraph(
        "The system operates as a modular, web-centric enterprise application following Django's Model-View-Template (MVT) "
        "pattern. It coordinates interactions between workshop service advisors, floor mechanics, inventory managers, "
        "accountants, and vehicle owners over secure HTTPS channels.",
        body_style
    ))

    story.append(Paragraph("2.2 Product Functions", h2_style))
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

    story.append(Paragraph("2.3 User Classes and Characteristics", h2_style))
    uclass_data = [
        [Paragraph("ID", th_style), Paragraph("User Class", th_style), Paragraph("Operational Scope & Privileges", th_style)],
        [Paragraph("U-1", td_bold), Paragraph("System Admin", td_style), Paragraph("Full system access: user provisioning, security audits, database maintenance, system configuration.", td_style)],
        [Paragraph("U-2", td_bold), Paragraph("Workshop Manager", td_style), Paragraph("Oversees workshop floor, mechanic assignments, approves estimates, reviews revenue & analytics.", td_style)],
        [Paragraph("U-3", td_bold), Paragraph("Receptionist", td_style), Paragraph("Handles booking, client intake, job card creation, invoicing, payment collection, and customer communication.", td_style)],
        [Paragraph("U-4", td_bold), Paragraph("Mechanic / Tech", td_style), Paragraph("Fills inspection checklists, updates repair progress notes, and requests spare parts for assigned jobs.", td_style)],
        [Paragraph("U-5", td_bold), Paragraph("Customer", td_style), Paragraph("Self-service access: tracks active repairs, approves/rejects cost estimates, and views invoice receipts.", td_style)],
    ]
    t_uc = Table(uclass_data, colWidths=[0.5*inch, 1.6*inch, 4.6*inch])
    t_uc.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_accent),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
    ]))
    story.append(t_uc)
    story.append(Spacer(1, 6))

    story.append(Paragraph("2.4 Operating Environment", h2_style))
    story.append(Paragraph(
        "• <b>Server:</b> Linux (Ubuntu 22.04/24.04 LTS), Python 3.12+, Django 6.0.6, Gunicorn / Nginx.<br/>"
        "• <b>Database:</b> PostgreSQL 15+ (Production) with ACID compliance; SQLite for testing/CI.<br/>"
        "• <b>Clients:</b> Modern browsers (Chrome, Firefox, Safari, Edge) across Desktop, iPad/Tablet, and Mobile viewports.",
        body_style
    ))

    story.append(Paragraph("2.5 Design and Implementation Constraints", h2_style))
    story.append(Paragraph(
        "• <b>Concurrency:</b> Inventory stock decrements must execute atomically via <code>F()</code> expressions inside database transactions.<br/>"
        "• <b>Security:</b> Strict RBAC enforced via <code>@role_required</code> decorators; CSRF token validation on all mutations.<br/>"
        "• <b>AI Reliability:</b> Chatbot includes local fallback indexing if external LLM APIs experience latency or downtime.",
        body_style
    ))

    story.append(Paragraph("2.6 Assumptions and Dependencies", h2_style))
    story.append(Paragraph(
        "Workshop floor is equipped with stable Wi-Fi and mobile tablet terminals for mechanics. System depends on external "
        "LLM gateway (OpenRouter/OpenAI) for real-time generative chat features.",
        body_style
    ))

    story.append(PageBreak())

    # ─── 3. EXTERNAL INTERFACES & 4. DOMAIN MODEL ───────────────────────────
    story.append(Paragraph("3. External Interface Requirements", h1_style))
    story.append(Paragraph("3.1 User Interfaces", h2_style))
    story.append(Paragraph(
        "The user interface follows a modern Dark Theme with glassmorphism design variables (<code>#0F172A</code> deep navy background, "
        "translucent frosted cards with <code>backdrop-filter: blur(12px)</code>, vibrant status pills). Layouts are fully responsive "
        "and provide dedicated print stylesheets for A4 invoices and job cards.",
        body_style
    ))
    story.append(Paragraph("3.2 Hardware Interfaces", h2_style))
    story.append(Paragraph("Supports standard network laser printers and ESC/POS thermal receipt printers for physical customer receipts.", body_style))
    
    story.append(Paragraph("3.3 Software & Communications Interfaces", h2_style))
    story.append(Paragraph(
        "• <b>PostgreSQL 16:</b> Relational database communication over standard TCP/IP port 5432.<br/>"
        "• <b>AI LLM APIs:</b> JSON REST communication over HTTPS with OpenRouter/OpenAI.<br/>"
        "• <b>RSS Feed:</b> Google News Automotive RSS aggregation with 15-minute memory cache TTL.<br/>"
        "• <b>Network:</b> TLS 1.3 encrypted HTTPS protocol on port 443.",
        body_style
    ))

    story.append(Spacer(1, 8))
    story.append(Paragraph("4. Domain Model (Entity Schema)", h1_style))
    
    domain_data = [
        [Paragraph("Entity", th_style), Paragraph("Key Attributes", th_style), Paragraph("Relationships & Cardinality", th_style)],
        [Paragraph("User", td_bold), Paragraph("id, username, email, role (5 tiers), is_active", td_style), Paragraph("1-to-Many JobCards (assigned mechanic), 1-to-1 Customer (portal)", td_style)],
        [Paragraph("Customer", td_bold), Paragraph("id, full_name, phone_number, email, address", td_style), Paragraph("1-to-Many Vehicles, 1-to-Many Appointments, 1-to-1 User", td_style)],
        [Paragraph("Vehicle", td_bold), Paragraph("id, registration_number, brand, model_name, year, VIN", td_style), Paragraph("Many-to-1 Customer, 1-to-Many JobCards", td_style)],
        [Paragraph("Appointment", td_bold), Paragraph("id, appointment_number, date_time, status, reason", td_style), Paragraph("Many-to-1 Customer, Many-to-1 Vehicle, 1-to-1 JobCard (optional)", td_style)],
        [Paragraph("JobCard", td_bold), Paragraph("id, job_number, status (6 states), complaint, diagnosis, cost", td_style), Paragraph("1-to-1 Inspection, 1-to-1 Estimate, 1-to-1 Invoice, 1-to-Many Logs", td_style)],
        [Paragraph("Inspection", td_bold), Paragraph("id, odometer, brakes, tyres, battery, fluids, notes", td_style), Paragraph("1-to-1 JobCard (technical health audit)", td_style)],
        [Paragraph("Estimate", td_bold), Paragraph("id, estimate_number, parts_total, labor_total, status", td_style), Paragraph("1-to-1 JobCard, Many-to-1 Customer (approval gate)", td_style)],
        [Paragraph("Part (Inventory)", td_bold), Paragraph("id, part_number, name, quantity_on_hand, reorder_level, cost", td_style), Paragraph("1-to-Many StockMovements, referenced in Invoices & Estimates", td_style)],
        [Paragraph("StockMovement", td_bold), Paragraph("id, movement_type (in/out/adj), quantity, reference, date", td_style), Paragraph("Many-to-1 Part (atomic F() ledger)", td_style)],
        [Paragraph("Invoice", td_bold), Paragraph("id, invoice_number, subtotal, tax_amount, total, status, paid_at", td_style), Paragraph("1-to-1 JobCard, 1-to-Many InvoiceLines", td_style)],
    ]
    t_dom = Table(domain_data, colWidths=[1.1*inch, 2.7*inch, 2.9*inch])
    t_dom.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_accent),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
    ]))
    story.append(t_dom)
    story.append(PageBreak())

    # ─── 5. SYSTEM FEATURES (USE CASES) ─────────────────────────────────────
    story.append(Paragraph("5. System Features (Detailed Use Cases)", h1_style))
    story.append(Paragraph("This section specifies core operational workflows adhering strictly to the structured IEEE format.", body_style))

    # Helper function for rendering structured use case tables
    def make_uc_table(uc_id, uc_title, brief_desc, trigger, preconds, basic_flow, alt_flows, postcond, rules):
        elements = []
        elements.append(Paragraph(f"<b>5.{uc_id.split('-')[1]} {uc_id}: {uc_title}</b>", h2_style))
        
        # Meta table
        meta_rows = [
            [Paragraph("Brief Description", td_bold), Paragraph(brief_desc, td_style)],
            [Paragraph("Business Trigger", td_bold), Paragraph(trigger, td_style)],
            [Paragraph("Preconditions", td_bold), Paragraph(preconds, td_style)],
        ]
        t_meta = Table(meta_rows, colWidths=[1.6*inch, 5.1*inch])
        t_meta.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
            ('BACKGROUND', (0,0), (0,-1), colors.HexColor("#F1F5F9")),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ]))
        elements.append(t_meta)
        elements.append(Spacer(1, 4))

        # Basic Flow table
        flow_rows = [[Paragraph("Line", th_style), Paragraph("System Actor Action", th_style), Paragraph("System Response", th_style)]]
        for line_num, actor_act, sys_resp in basic_flow:
            flow_rows.append([Paragraph(str(line_num), td_bold), Paragraph(actor_act, td_style), Paragraph(sys_resp, td_style)])
        t_flow = Table(flow_rows, colWidths=[0.5*inch, 3.1*inch, 3.1*inch])
        t_flow.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), c_cyan),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
        ]))
        elements.append(t_flow)
        elements.append(Spacer(1, 4))

        # Post condition & rules
        tail_rows = [
            [Paragraph("Post Condition", td_bold), Paragraph(postcond, td_style)],
            [Paragraph("Alternate Flows", td_bold), Paragraph(alt_flows, td_style)],
            [Paragraph("Business Rules", td_bold), Paragraph(rules, td_style)],
        ]
        t_tail = Table(tail_rows, colWidths=[1.6*inch, 5.1*inch])
        t_tail.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
            ('BACKGROUND', (0,0), (0,-1), colors.HexColor("#F1F5F9")),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ]))
        elements.append(t_tail)
        elements.append(Spacer(1, 8))
        return elements

    # UC-01
    story.extend(make_uc_table(
        "UC-01", "Book and Check-In Service Appointment",
        "Allows Receptionist or Customer to schedule a service visit and execute front-desk vehicle intake.",
        "Customer requests service booking or physically arrives at workshop intake bay.",
        "Customer and Vehicle profiles exist or are created during intake; user authenticated.",
        [
            (1, "User fills appointment form with Customer, Vehicle, requested date/time, and complaint.", "System validates slot availability, generates unique appointment_number, and sets status to Scheduled."),
            (2, "On arrival, Receptionist locates appointment in Today's Queue and clicks [Check-In].", "System transitions status to Checked-In, initializes linked draft Job Card, and loads Job Card editor."),
        ],
        "AF-01: Walk-in intake without prior appointment spawns Job Card directly. AF-02: Customer cancels appointment.",
        "Appointment marked Checked-In; draft Job Card initialized in Pending status.",
        "BR-01: Cannot book appointments in the past. BR-02: Vehicle can have at most one active appointment."
    ))

    # UC-02
    story.extend(make_uc_table(
        "UC-02", "Create and Allocate Job Card",
        "Formalizes work order, assigns certified mechanic, captures diagnostics, and schedules delivery.",
        "Vehicle is checked into workshop for diagnosis and repair execution.",
        "Customer and Vehicle exist; user has Receptionist, Manager, or Admin role.",
        [
            (1, "User opens /jobcards/create/ and selects Customer.", "System dynamically filters Vehicle dropdown to only show customer-owned vehicles."),
            (2, "User selects Vehicle, primary services, assigns Mechanic, and inputs complaint.", "System validates vehicle ownership, generates unique job_number, and logs status pending."),
            (3, "System dispatches task notification to the assigned mechanic's workbench.", "Mechanic sees new job card immediately on their dashboard queue."),
        ],
        "AF-01: Selected vehicle does not belong to chosen customer -> validation blocks submission.",
        "Job Card persisted in 'pending' state with initial JobCardStatusLog entry.",
        "BR-03: Job numbers follow sequential pattern JOB-YYYYMM-XXXX. BR-04: Assigned user must have mechanic role."
    ))

    story.append(PageBreak())

    # UC-03
    story.extend(make_uc_table(
        "UC-03", "Perform Technical Vehicle Inspection",
        "Mechanic completes digital multi-point safety checklist before physical teardown/repair.",
        "Mechanic accepts pending Job Card and commences physical inspection.",
        "Job Card is assigned to authenticated mechanic and in pending/in_progress state.",
        [
            (1, "Mechanic clicks [Start Inspection] on assigned Job Card.", "System renders digital inspection checklist (Brakes, Tyres, Battery, Suspension, Fluids, Odometer)."),
            (2, "Mechanic inputs odometer, grades component conditions (Good/Warning/Critical), and saves.", "System validates fields, creates 1-to-1 Inspection record, computes health score, and updates Job Card."),
        ],
        "AF-01: Critical safety defect discovered -> System flags Job Card with high-priority safety alert.",
        "Inspection record permanently attached to Job Card; diagnostic findings ready for estimation.",
        "BR-05: Odometer reading cannot be lower than previously recorded vehicle odometer value."
    ))

    # UC-04
    story.extend(make_uc_table(
        "UC-04", "Generate and Approve Cost Estimate",
        "Service Manager compiles parts and labor quotation for vehicle owner approval.",
        "Technical inspection identifies repair requirements with associated cost implications.",
        "Job Card and Inspection completed; parts catalog priced.",
        [
            (1, "Manager creates Estimate referencing Job Card and inspection findings.", "System pre-fills customer details and computes parts_total, labor_total, taxes, and grand total."),
            (2, "Manager marks status as 'Sent' to dispatch estimate to Customer Portal.", "System generates estimate_number (EST-YYYYMM-XXXX) and alerts customer."),
            (3, "Customer logs into portal, reviews line items, and clicks [Approve Estimate].", "System records approved_at timestamp, sets status to Approved, and updates Job Card to in_progress."),
        ],
        "AF-01: Customer rejects estimate with feedback -> Manager revises line items and resubmits.",
        "Estimate status marked Approved; mechanic workbench unlocked for parts consumption.",
        "BR-06: No parts can be disbursed from inventory without an Approved Estimate or Manager override."
    ))

    # UC-05
    story.extend(make_uc_table(
        "UC-05", "Job Card Execution & Parts Requisition",
        "Mechanic performs repair work, logs progress notes, and requests spare parts from stock.",
        "Approved Job Card is active on the workshop floor.",
        "Job Card in_progress; requested spare parts in stock.",
        [
            (1, "Mechanic requests required parts from inventory via Job Card interface.", "System verifies quantity_on_hand for each requested SKU."),
            (2, "Storekeeper/Mechanic confirms issuance.", "System executes atomic StockMovement (out), decrements stock via F() expressions, and attaches parts to job lines."),
            (3, "Mechanic completes physical repairs, enters work notes, and clicks [Mark Completed].", "System transitions status to completed, logs timestamp in JobCardStatusLog, and notifies Billing."),
        ],
        "AF-01: Part out of stock -> System transitions Job Card status to waiting_parts and alerts procurement.",
        "Job Card status is 'completed'; stock levels accurately updated in database.",
        "BR-07: Stock movements must be atomic to prevent race conditions during concurrent requisitions."
    ))

    story.append(PageBreak())

    # UC-06 & UC-08
    story.extend(make_uc_table(
        "UC-06", "Finalize Invoice and Process Payment",
        "Receptionist aggregates billable services and parts, applies discounts/tax, and collects payment.",
        "Job Card reaches 'completed' status and vehicle is ready for pickup.",
        "Job Card is completed; invoice not yet settled.",
        [
            (1, "Receptionist clicks [Generate Invoice] on completed Job Card.", "System compiles InvoiceLines from services and consumed parts, calculating subtotal and taxes."),
            (2, "Receptionist reviews totals and clicks [Issue Invoice].", "System creates invoice_number (INV-YYYYMM-XXXX) and sets status to issued."),
            (3, "Customer pays via Cash/Card; Receptionist records transaction.", "System sets invoice status to paid, records paid_at timestamp, and updates Job Card to delivered."),
            (4, "Receptionist prints official tax receipt.", "System renders print-optimized A4 receipt layout."),
        ],
        "AF-01: Billing dispute -> Manager voids invoice and issues revised billing.",
        "Invoice status is 'paid'; Job Card status is 'delivered'; financial analytics updated.",
        "BR-08: Paid invoices are immutable and cannot be deleted or modified."
    ))

    story.extend(make_uc_table(
        "UC-08", "AI RAG Assistant Operational Intelligence",
        "Staff interacts with embedded AI to query job progress, inventory, and diagnostic knowledge.",
        "User enters natural language question in chat drawer (e.g., 'What parts are needed for JOB-0042?').",
        "User authenticated; RAG knowledge embeddings synchronized via database signals.",
        [
            (1, "User sends chat query via sidebar widget.", "JavaScript client asynchronously POSTs message to /chatbot/api/query/."),
            (2, "Retrieval engine extracts intent and queries KnowledgeDocument vector embeddings.", "System builds factual grounded context from live database records."),
            (3, "System prompts LLM (OpenRouter/OpenAI) and returns streaming markdown response.", "User views grounded, context-accurate answer within 2 seconds."),
        ],
        "AF-01: External LLM API timeout -> System falls back gracefully to local text-match retrieval.",
        "Interaction recorded in ChatHistory; user receives accurate answer.",
        "BR-09: AI Assistant responses must strictly adhere to database ground truth."
    ))

    story.append(PageBreak())

    # ─── 6. NON-FUNCTIONAL REQUIREMENTS ─────────────────────────────────────
    story.append(Paragraph("6. Other Nonfunctional Requirements", h1_style))
    
    nfr_data = [
        [Paragraph("Category", th_style), Paragraph("Specification & Metric", th_style), Paragraph("Verification Method", th_style)],
        [Paragraph("6.1 Performance", td_bold), Paragraph("• Standard CRUD page load: <b>< 800 ms</b>.<br/>• Database queries optimized via <code>select_related</code> and <code>prefetch_related</code>.<br/>• AI RAG response latency: <b>< 2.5 seconds</b>.<br/>• Executive analytics dashboard load: <b>< 1.5 seconds</b> for 10k+ records.", td_style), Paragraph("Automated Locust load testing & Django Debug Toolbar query profiler.", td_style)],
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

    # ─── 7. OTHER REQUIREMENTS ──────────────────────────────────────────────
    story.append(Paragraph("7. Other Requirements", h1_style))
    story.append(Paragraph(
        "• <b>7.1 Database & Concurrency:</b> PostgreSQL 15+ engine with serialized atomic <code>F()</code> updates for stock management.<br/>"
        "• <b>7.2 Disaster Recovery:</b> Automated daily <code>pg_dump</code> database snapshots at 00:00 with 30-day retention; RPO &le; 24h, RTO &le; 1h.<br/>"
        "• <b>7.3 Timezone & Localization:</b> System time locked to <code>Asia/Dhaka</code> (UTC+6); dynamic currency formatting ($ / ৳ / €).",
        body_style
    ))
    story.append(Spacer(1, 10))

    # ─── APPENDICES ─────────────────────────────────────────────────────────
    story.append(Paragraph("Appendix A: Glossary", h1_style))
    gloss_data = [
        [Paragraph("Term", th_style), Paragraph("Definition", th_style)],
        [Paragraph("Job Card", td_bold), Paragraph("Primary operational work order capturing customer complaints, assigned technician, inspection checklist, parts consumed, and labor fees.", td_style)],
        [Paragraph("VIN / Chassis No.", td_bold), Paragraph("Vehicle Identification Number; unique 17-character alphanumeric code identifying the motor vehicle.", td_style)],
        [Paragraph("RAG Assistant", td_bold), Paragraph("Retrieval-Augmented Generation AI system querying live PostgreSQL database vector embeddings to answer operational questions accurately.", td_style)],
        [Paragraph("Stock Movement", td_bold), Paragraph("Immutable ledger entry recording addition (in), consumption (out), or physical audit adjustments of inventory parts.", td_style)],
        [Paragraph("Estimate", td_bold), Paragraph("Formal pre-repair cost quotation requiring explicit customer sign-off before parts and labor are committed.", td_style)],
    ]
    t_gl = Table(gloss_data, colWidths=[1.8*inch, 4.9*inch])
    t_gl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_accent),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#F8FAFC"), colors.white]),
    ]))
    story.append(t_gl)
    story.append(Spacer(1, 10))

    story.append(Paragraph("Appendix D: To Be Determined (TBD) List", h1_style))
    tbd_data = [
        [Paragraph("Item ID", th_style), Paragraph("Domain Area", th_style), Paragraph("Pending Decision / Requirement Description", th_style), Paragraph("Owner", th_style)],
        [Paragraph("TBD-01", td_bold), Paragraph("Online Payments", td_style), Paragraph("Integration of automated payment gateways (Stripe / SSLCommerz / bKash) into Customer Portal.", td_style), Paragraph("Workshop Owner", td_style)],
        [Paragraph("TBD-02", td_bold), Paragraph("SMS Notifications", td_style), Paragraph("Automated SMS dispatch on job status transitions via telecom gateway.", td_style), Paragraph("Service Manager", td_style)],
        [Paragraph("TBD-03", td_bold), Paragraph("OBD-II Telematics", td_style), Paragraph("Direct import of Diagnostic Trouble Codes (DTC) via Bluetooth OBD-II scanner into Inspection records.", td_style), Paragraph("Tech Lead", td_style)],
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

    # Build Document
    doc.build(story, canvasmaker=SRSNumberedCanvas)
    print(f"[SUCCESS] Generated SRS PDF at: {filename}")


if __name__ == "__main__":
    output_pdf = os.path.join(os.path.dirname(__file__), "Software_Requirements_Specification_Car_Workshop.pdf")
    build_srs_pdf(output_pdf)
