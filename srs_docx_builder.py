"""
DOCX Builder for Enterprise 40+ Page SRS
Car Workshop Management System (CWMS) v1.0
"""
import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

import srs_data

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table, color="CBD5E1", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def build_docx(filename="Car_Workshop_System_SRS_Complete_v1.0.docx"):
    doc = Document()

    # 1. Page Setup & Margins
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

        # Header & Footer
        header = section.header
        hp = header.paragraphs[0]
        hp.text = "Car Workshop Management System (CWMS) — Software Requirements Specification"
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hp.style.font.name = "Arial"
        hp.style.font.size = Pt(8.5)
        hp.style.font.color.rgb = RGBColor(100, 116, 139)

        footer = section.footer
        fp = footer.paragraphs[0]
        fp.text = "Automotive Solutions Ltd. — Confidential & Proprietary  |  IEEE Std 830-1998 / ISO 29148"
        fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        fp.style.font.name = "Arial"
        fp.style.font.size = Pt(8.5)
        fp.style.font.color.rgb = RGBColor(100, 116, 139)

    # Color Palette
    c_navy = RGBColor(15, 23, 42)
    c_blue = RGBColor(30, 58, 138)
    c_cyan = RGBColor(2, 132, 199)
    c_dark = RGBColor(30, 41, 59)
    c_muted = RGBColor(100, 116, 139)

    def add_title(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(30)
        p.paragraph_format.space_after = Pt(8)
        run = p.add_run(text)
        run.font.name = "Arial"
        run.font.size = Pt(24)
        run.font.bold = True
        run.font.color.rgb = c_navy
        return p

    def add_subtitle(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(14)
        run = p.add_run(text)
        run.font.name = "Arial"
        run.font.size = Pt(14)
        run.font.color.rgb = c_cyan
        return p

    def add_h1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = "Arial"
        run.font.size = Pt(15)
        run.font.bold = True
        run.font.color.rgb = c_blue
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = "Arial"
        run.font.size = Pt(12)
        run.font.bold = True
        run.font.color.rgb = c_navy
        return p

    def add_h3(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = "Arial"
        run.font.size = Pt(10.5)
        run.font.bold = True
        run.font.color.rgb = c_blue
        return p

    def add_body(text, bold_prefix=None, italic=False):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            r_b = p.add_run(bold_prefix)
            r_b.font.name = "Calibri"
            r_b.font.size = Pt(10)
            r_b.font.bold = True
            r_b.font.color.rgb = c_navy
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(10)
        run.font.italic = italic
        run.font.color.rgb = c_dark
        return p

    def add_bullet(text, bold_prefix=None):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            r_b = p.add_run(bold_prefix)
            r_b.font.name = "Calibri"
            r_b.font.size = Pt(10)
            r_b.font.bold = True
            r_b.font.color.rgb = c_navy
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(10)
        run.font.color.rgb = c_dark
        return p

    def create_table(headers, rows, col_widths=None, header_bg="1E3A8A", zebra=True):
        table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(table, color="CBD5E1")

        # Header Row
        hdr_cells = table.rows[0].cells
        for idx, title in enumerate(headers):
            hdr_cells[idx].text = title
            set_cell_background(hdr_cells[idx], header_bg)
            set_cell_margins(hdr_cells[idx], top=100, bottom=100, left=120, right=120)
            p = hdr_cells[idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in p.runs:
                run.font.name = "Arial"
                run.font.size = Pt(9)
                run.font.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)

        # Body Rows
        for r_idx, row_data in enumerate(rows):
            row_cells = table.rows[r_idx + 1].cells
            bg_color = "F8FAFC" if (r_idx % 2 == 0 and zebra) else "FFFFFF"
            for c_idx, val in enumerate(row_data):
                row_cells[c_idx].text = str(val)
                set_cell_background(row_cells[c_idx], bg_color)
                set_cell_margins(row_cells[c_idx], top=80, bottom=80, left=120, right=120)
                p = row_cells[c_idx].paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                for run in p.runs:
                    run.font.name = "Calibri"
                    run.font.size = Pt(9)
                    run.font.color.rgb = c_dark

        if col_widths:
            for row in table.rows:
                for idx, w in enumerate(col_widths):
                    row.cells[idx].width = Inches(w)

        doc.add_paragraph().paragraph_format.space_after = Pt(4)
        return table

    # ─── COVER PAGE ─────────────────────────────────────────────────────────
    add_title("Software Requirements Specification (SRS)")
    add_subtitle("Car Workshop Management System (CWMS) v1.0")
    
    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.paragraph_format.space_before = Pt(10)
    p_meta.paragraph_format.space_after = Pt(20)
    r_meta = p_meta.add_run(
        f"Document Version: {srs_data.DOC_VERSION}  |  Status: {srs_data.DOC_STATUS}\n"
        f"Standard: {srs_data.STANDARDS_REF}\n"
        "Architecture: Python 3.12 / Django 6.0 / PostgreSQL 16 / OpenRouter RAG AI"
    )
    r_meta.font.name = "Arial"
    r_meta.font.size = Pt(10.5)
    r_meta.font.color.rgb = c_muted

    p_author = doc.add_paragraph()
    p_author.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_author.paragraph_format.space_before = Pt(30)
    r_auth = p_author.add_run(
        f"Prepared by: {srs_data.PREPARED_BY}\n"
        f"Organization: {srs_data.ORGANIZATION}\n"
        f"Date of Baseline: {srs_data.CREATION_DATE}\n"
        "Target Deployment: Production Cloud / Dedicated Automotive Workshop Terminals"
    )
    r_auth.font.name = "Calibri"
    r_auth.font.size = Pt(10)
    r_auth.font.color.rgb = c_dark

    doc.add_page_break()

    # ─── DOCUMENT APPROVAL & REVISION HISTORY ───────────────────────────────
    add_h1("Document Sign-Off & Approval Matrix")
    add_body("The following executive stakeholders and technical leads have reviewed and formally approved this Software Requirements Specification baseline:")
    
    appr_headers = ["Role / Title", "Name", "Organization / Department", "Approval Date", "Signature Status"]
    appr_rows = [
        ["Managing Director", "Chief Executive Officer", "Automotive Solutions Ltd.", "2026-08-20", "APPROVED (Digital)"],
        ["Lead Systems Architect", "Principal Architect", "Enterprise Solutions Board", "2026-08-20", "APPROVED (Digital)"],
        ["Product Manager / BA", "Lead Business Analyst", "Product Strategy Division", "2026-08-19", "APPROVED (Digital)"],
        ["Lead QA & Security Officer", "QA & Compliance Lead", "Testing & Security Board", "2026-08-20", "APPROVED (Digital)"],
        ["Workshop Floor Manager", "Service Operations Lead", "Central Service Centre", "2026-08-18", "APPROVED (Digital)"]
    ]
    create_table(appr_headers, appr_rows, col_widths=[1.5, 1.4, 1.6, 0.9, 1.1])

    add_h1("Revision History & Baseline Milestones")
    rev_headers = ["Author / Role", "Date", "Reason For Changes & Milestone Description", "Ver.", "Approval Date"]
    rev_rows = [[a, d, r, v, ap] for a, d, r, v, ap in srs_data.REVISION_HISTORY]
    create_table(rev_headers, rev_rows, col_widths=[1.4, 0.8, 2.7, 0.5, 1.1])

    doc.add_page_break()

    # ─── TABLE OF CONTENTS SUMMARY ──────────────────────────────────────────
    add_h1("Table of Contents")
    toc_text = [
        ("1. Introduction\n", True),
        ("   1.1 Purpose & Strategic Objectives  |  1.2 Document Conventions & Notation\n   1.3 Intended Audience & Stakeholder Matrix  |  1.4 Product Scope & Business Drivers\n   1.5 Applicable Standards & References\n", False),
        ("2. Overall Description\n", True),
        ("   2.1 Product Perspective & Context Architecture  |  2.2 Detailed Product Functions Breakdown\n   2.3 User Classes, Personas & Characteristics  |  2.4 Operating Environment & Technical Stack\n   2.5 Design, Architecture & Implementation Constraints  |  2.6 User Documentation & Training\n   2.7 Assumptions, Dependencies & Risk Analysis\n", False),
        ("3. External Interface Requirements\n", True),
        ("   3.1 User Interfaces & Glassmorphism Design System  |  3.2 Hardware Interfaces & Barcode Scanners\n   3.3 Software Interfaces (PostgreSQL, LLM REST Gateway, RSS)  |  3.4 Communications Protocols & Network Security\n", False),
        ("4. Domain Model & Complete Database Data Dictionary\n", True),
        ("   4.1 Entity Relationship Model  |  4.2 Complete 15-Table Relational Data Dictionary\n", False),
        ("5. System Features & Detailed Structured Use Cases\n", True),
        ("   5.1 UC-01: User Authentication & Role Dashboard Routing  |  5.2 UC-02: Customer Profile Lifecycle Management\n   5.3 UC-03: Vehicle Registration & Profile Tracking  |  5.4 UC-04: Service Appointment Booking\n   5.5 UC-05: Express Vehicle Intake & Reception Check-In  |  5.6 UC-06: Job Card Creation & Allocation\n   5.7 UC-07: Multi-Point Technical Vehicle Inspection  |  5.8 UC-08: Cost Estimation & Customer Approval\n   5.9 UC-09: Floor Repair Execution & Labor Logging  |  5.10 UC-10: Spare Part Requisition & Stock Movements\n   5.11 UC-11: Inventory Replenishment & Reorder Thresholds  |  5.12 UC-12: Job Completion & Handover\n   5.13 UC-13: Tax Invoicing & Multi-Method Payment  |  5.14 UC-14: AI RAG Assistant Operational Intelligence\n   5.15 UC-15: Customer Portal Self-Service Tracking  |  5.16 UC-16: Executive Analytics & RSS Intelligence\n   5.17 UC-17: Audit Logging & Security Event Monitoring  |  5.18 UC-18: Supplier PO & Parts Receiving\n", False),
        ("6. Other Non-Functional Requirements\n", True),
        ("   6.1 Performance & Scalability SLAs  |  6.2 Workshop Safety & Environmental Disclaimers\n   6.3 Security & Cryptographic Controls (RBAC, CSRF, XSS)  |  6.4 Software Quality Attributes\n", False),
        ("7. Operational, Maintenance & Legal Requirements\n", True),
        ("   7.1 Database Transaction Integrity (Atomic F() Locking)  |  7.2 Backup & Disaster Recovery (RPO/RTO)\n   7.3 Data Retention & Privacy  |  7.4 Internationalization & Timezone Compliance\n", False),
        ("Appendices\n", True),
        ("   Appendix A: Comprehensive Domain Glossary  |  Appendix B: Analysis Models & State Machines\n   Appendix C: Complete UI Form Field Catalog (All Forms)  |  Appendix D: Requirements Traceability Matrix\n   Appendix E: To Be Determined (TBD) & Strategic Roadmap", False)
    ]
    p_toc = doc.add_paragraph()
    p_toc.paragraph_format.line_spacing = 1.2
    for t, b in toc_text:
        r = p_toc.add_run(t)
        r.font.name = "Calibri"
        r.font.size = Pt(9.5)
        r.font.bold = b
        r.font.color.rgb = c_navy if b else c_dark

    doc.add_page_break()

    # ─── SECTION 1: INTRODUCTION ────────────────────────────────────────────
    add_h1("1. Introduction")
    add_h2("1.1 Purpose & Strategic Objectives")
    add_body(
        "This Software Requirements Specification (SRS) provides the complete, authoritative engineering blueprint "
        "for the Car Workshop Management System (CWMS) v1.0. The system is architected to digitalize, streamline, and "
        "unify all operational, mechanical, logistical, and financial facets of modern automotive repair centres."
    )
    add_bullet("Zero-Paper Workshop Operations: Fully digital work order lifecycle from intake to delivery.", "Operational Efficiency: ")
    add_bullet("Atomic inventory consumption expressions preventing negative stock counts and shrinkage.", "Inventory Precision: ")
    add_bullet("Dedicated portal providing transparent repair steppers and instant digital quote approvals.", "Customer Retention: ")
    add_bullet("Embedded Retrieval-Augmented Generation (RAG) assistant querying live relational data.", "AI-Powered Intelligence: ")

    add_h2("1.2 Document Conventions & Notation")
    add_body(
        "This document complies with IEEE Std 830-1998 guidelines and ISO/IEC/IEEE 29148:2018 standards. "
        "Keywords 'MUST', 'MUST NOT', 'REQUIRED', 'SHALL', 'SHALL NOT', 'SHOULD', and 'MAY' are interpreted "
        "as described in RFC 2119. Requirements are tagged using unambiguous hierarchical identifiers: "
        "FR-xx (Functional), NFR-xx (Non-Functional), UC-xx (Use Cases), BR-xx (Business Rules), and S-xx (Stakeholders)."
    )

    add_h2("1.3 Intended Audience & Stakeholder Matrix")
    add_body("The table below specifies the stakeholder community, their operational interests, and recommended reading focus:")
    stk_headers = ["ID", "Stakeholder Group", "Operational Role & System Focus Area"]
    stk_rows = [[s[0], s[1], s[2]] for s in srs_data.STAKEHOLDERS]
    create_table(stk_headers, stk_rows, col_widths=[0.6, 1.8, 4.1])

    add_h2("1.4 Product Scope & Business Value Drivers")
    add_body(
        "The Car Workshop Management System is a centralized, cloud-ready, web-based platform tailored for automotive "
        "workshops, multi-bay repair garages, dealership service departments, and fleet maintenance facilities. "
        "It eliminates communication gaps between reception advisors, floor technicians, parts storekeepers, and vehicle owners."
    )

    add_h2("1.5 Applicable Standards & Regulatory References")
    add_bullet("IEEE Std 830-1998: Recommended Practice for Software Requirements Specifications.")
    add_bullet("ISO/IEC 27001 / OWASP Top 10: Information Security and Web Application Security Standards.")
    add_bullet("PostgreSQL 16 Enterprise ACID Transaction & Concurrency Documentation.")
    add_bullet("OpenAI / OpenRouter API Standards for Vector Embedding Generation and RAG Architectures.")

    doc.add_page_break()

    # ─── SECTION 2: OVERALL DESCRIPTION ─────────────────────────────────────
    add_h1("2. Overall Description")
    add_h2("2.1 Product Perspective & Context Architecture")
    add_body(
        "CWMS is structured following the Model-View-Template (MVT) design pattern within the Django 6.0 enterprise framework. "
        "It operates as a unified web application serving five primary client interfaces: Reception Desk, Mechanic Tablet Workbench, "
        "Storekeeper Terminal, Manager Analytics Suite, and Customer Self-Service Portal."
    )

    add_h2("2.2 Detailed Product Functions Breakdown")
    add_bullet("5-tier role provisioning with custom view decorators and dynamic permissions.", "1. Authentication & RBAC: ")
    add_bullet("Client management with VIN validation, plate tracking, and service history.", "2. Customer & Vehicle Profiles: ")
    add_bullet("Calendar scheduling with real-time bay allocation and queue check-in.", "3. Appointment Scheduling: ")
    add_bullet("6-stage status workflow with immutable audit logs and time tracking.", "4. Job Card Lifecycle Engine: ")
    add_bullet("15-point diagnostic checklist covering engine, brakes, tyres, fluids, and photo uploads.", "5. Technical Health Inspection: ")
    add_bullet("Itemized parts and labor quotations requiring digital customer sign-off.", "6. Quotations & Cost Estimates: ")
    add_bullet("Atomic stock movement ledgers with F() expression decrements and reorder triggers.", "7. Real-Time Inventory Control: ")
    add_bullet("Automated VAT calculations, labor aggregation, discount handling, and print receipts.", "8. Billing, Tax Invoicing & Payments: ")
    add_bullet("Revenue margins, mechanic turnaround KPIs, and Google News RSS feed integration.", "9. Executive Business Analytics: ")
    add_bullet("Natural language AI querying live database vector embeddings.", "10. RAG Assistant: ")

    add_h2("2.3 User Classes, Personas & Detailed Characteristics")
    uc_headers = ["ID", "User Class", "Operational Persona, Responsibilities & Access Scope"]
    uc_rows = [[u[0], u[1], u[2]] for u in srs_data.USER_CLASSES]
    create_table(uc_headers, uc_rows, col_widths=[0.6, 1.8, 4.1])

    add_h2("2.4 Comprehensive Operating Environment & System Requirements")
    add_bullet("Linux (Ubuntu Server 22.04 / 24.04 LTS), Windows Server 2022. Memory: 8GB+ RAM, 4 vCPUs.", "Server Operating System: ")
    add_bullet("Python 3.12+, Django 6.0.6, Django REST Framework, Gunicorn / WSGI.", "Application Runtime: ")
    add_bullet("PostgreSQL 15+ (Production) with ACID serializable transactions; SQLite3 for local unit tests.", "Relational Database: ")
    add_bullet("Chrome 120+, Firefox 120+, Safari 17+, Edge 120+ across Desktop, iPad, Android Tablets.", "Client Browsers: ")
    add_bullet("HTTPS over TCP port 443 with TLS 1.3 encryption enforced.", "Network Security: ")

    add_h2("2.5 Design, Architecture & Implementation Constraints")
    add_bullet("Stock level updates must strictly execute inside @transaction.atomic blocks with F() expressions.", "Concurrency Locking: ")
    add_bullet("Zero horizontal data leakage; customer queries filtered strictly by authenticated profile.", "Tenant Data Isolation: ")
    add_bullet("Chatbot includes local hash-matching vector fallback when remote LLM APIs experience latency.", "Fault Tolerance: ")

    add_h2("2.6 User Documentation & Training Plan")
    add_body("Comprehensive PDF user guides for Service Advisors, Mechanics, and Managers, plus inline Customer Portal FAQ.")

    add_h2("2.7 Assumptions, Dependencies & Risk Analysis")
    add_bullet("Workshop floor is equipped with reliable high-speed Wi-Fi and ruggedized touchscreen tablets for mechanics.")
    add_bullet("Continuous uptime of OpenRouter / OpenAI API endpoints for real-time generative chat assistance.")

    doc.add_page_break()

    # ─── SECTION 3: EXTERNAL INTERFACES ─────────────────────────────────────
    add_h1("3. External Interface Requirements")
    add_h2("3.1 User Interfaces & Glassmorphism Design System")
    add_body(
        "The web interface employs a responsive Dark Theme with modern glassmorphism styling (#0F172A navy background, "
        "translucent frosted cards with backdrop-filter: blur(12px), cyan accent highlights). Reusable templates "
        "(module_list.html, module_form.html, module_confirm_delete.html) guarantee unified UX consistency."
    )
    add_h2("3.2 Hardware Interfaces")
    add_body("Supports ESC/POS thermal receipt printers (80mm), standard laser printers (A4 receipts), and USB/Bluetooth barcode scanners.")
    add_h2("3.3 Software Interfaces & Data Exchange")
    add_bullet("PostgreSQL 16 database connection via psycopg3 connection pooling.", "Database Engine: ")
    add_bullet("OpenRouter / OpenAI REST API integration over HTTPS JSON payloads.", "AI LLM Gateway: ")
    add_bullet("Google News Automotive RSS feed integration cached with 15-minute TTL.", "External Feeds: ")

    add_h2("3.4 Communications Protocols & Network Security")
    add_body("Enforces HTTPS TLS 1.3 encryption, secure HTTP-only session cookies, and strict CSRF token validation on all POST/PUT/DELETE calls.")

    doc.add_page_break()

    # ─── SECTION 4: DOMAIN MODEL & DATA DICTIONARY ──────────────────────────
    add_h1("4. Domain Model & Complete Database Data Dictionary")
    add_body(
        "The Car Workshop Management System database schema is organized across 9 modular Django applications. "
        "Below is the comprehensive data dictionary detailing all 15 core database tables, field types, constraints, and business logic:"
    )

    for dd in srs_data.DATA_DICTIONARIES:
        add_h2(f"Table: {dd['table']}")
        add_body(dd['desc'], bold_prefix="Description: ")
        f_headers = ["Field Name", "Data Type", "Constraints / Index", "Nullable", "Description & Business Rule"]
        f_rows = [[f[0], f[1], f[2], f[3], f[4]] for f in dd['fields']]
        create_table(f_headers, f_rows, col_widths=[1.2, 1.2, 1.2, 0.6, 2.3], header_bg="1E3A8A")
        doc.add_page_break()

    # ─── SECTION 5: DETAILED USE CASES (18 USE CASES) ───────────────────────
    add_h1("5. System Features & Detailed Structured Use Cases")
    add_body("This section provides the complete IEEE 830 use case specifications for all 18 primary operational workflows in CWMS:")

    for uc in srs_data.USE_CASES:
        add_h2(f"{uc['id']}: {uc['name']}")
        
        meta_h = ["Specification Element", "Detailed Requirement Description"]
        meta_r = [
            ["Primary & Secondary Actors", uc['actors']],
            ["Business Trigger", uc['trigger']],
            ["Preconditions", uc['preconditions']],
            ["Post-Condition (Success)", uc['postcond']]
        ]
        create_table(meta_h, meta_r, col_widths=[1.8, 4.7], header_bg="0F172A", zebra=False)

        add_h3(f"{uc['id']} Step-by-Step Execution Flow")
        flow_h = ["Line", "System Actor Action", "System Automated Response"]
        flow_r = [[str(l), a, s] for l, a, s in uc['basic_flow']]
        create_table(flow_h, flow_r, col_widths=[0.5, 3.0, 3.0], header_bg="0284C7")

        tail_h = ["Alternate Flows & Business Rules", "Specification Details"]
        tail_r = [
            ["Alternate Flows", uc['alt_flows']],
            ["Exception Handling", uc.get('exceptions', 'None')],
            ["Enforced Business Rules", uc['rules']]
        ]
        create_table(tail_h, tail_r, col_widths=[1.8, 4.7], header_bg="0F172A", zebra=False)
        doc.add_page_break()

    # ─── SECTION 6: NON-FUNCTIONAL REQUIREMENTS ─────────────────────────────
    add_h1("6. Other Non-Functional Requirements")
    nfr_headers = ["Category", "Detailed Technical Specification & SLA Metric", "Verification Method"]
    nfr_rows = [
        ["6.1 Performance & SLAs", "• Page load time: < 800 ms under 50 concurrent staff users.\n• Database query optimization via select_related and prefetch_related.\n• AI RAG stream initiation: < 2.5 seconds.\n• Analytics dashboard rendering: < 1.5 seconds across 10,000+ historical records.", "Automated Locust load testing & Django Debug Toolbar profiler."],
        ["6.2 Safety Disclaimers", "• Printed inspection sheets must include high-voltage EV battery and hoist safety warnings.\n• Safety-critical inspection items (e.g. brakes < 2mm) cannot be purged from audit history.", "Physical workshop audit & QA sign-off."],
        ["6.3 Security Controls", "• Strict RBAC across 5 roles using @role_required decorators.\n• CSRF tokens mandatory on all form mutations and AJAX calls.\n• Passwords hashed via PBKDF2-SHA256 (or Argon2).\n• SQL injection prevention via Django ORM parameterized queries.\n• Customer horizontal data isolation via tenant query filters.", "OWASP ZAP vulnerability scan & automated security unit tests."],
        ["6.4 Quality Attributes", "• Availability: 99.9% uptime during operational hours (07:00-20:00).\n• Reliability: Transactional integrity (@transaction.atomic) preventing orphan records.\n• Maintainability: Modular architecture across 9 domain apps.\n• Usability: High-contrast Dark Mode UI designed for shop-floor tablets.", "Uptime monitoring & automated CI test suite coverage > 85%."]
    ]
    create_table(nfr_headers, nfr_rows, col_widths=[1.3, 3.8, 1.4])

    add_h1("7. Operational, Maintenance & Legal Requirements")
    add_bullet("PostgreSQL 15+ engine with ACID compliance and serialized atomic F() updates for stock management.", "7.1 Database & Concurrency: ")
    add_bullet("Automated daily pg_dump database snapshots at 00:00 with 30-day retention; RPO <= 24h, RTO <= 1h.", "7.2 Disaster Recovery: ")
    add_bullet("Customer phone numbers and repair histories retained for 5 years per tax/regulatory laws.", "7.3 Data Retention & Archival: ")
    add_bullet("System time standardized on Asia/Dhaka (UTC+6); dynamic currency formatting ($ / ৳ / €).", "7.4 Timezone & Localization: ")

    doc.add_page_break()

    # ─── APPENDICES: GLOSSARY & FORM CATALOG ────────────────────────────────
    add_h1("Appendix A: Comprehensive Domain Glossary")
    gl_headers = ["Term", "Detailed Industry & Architectural Definition"]
    gl_rows = [
        ["Job Card", "Primary operational work order capturing customer complaints, assigned technician, inspection checklist, parts consumed, and labor fees."],
        ["VIN / Chassis No.", "Vehicle Identification Number; unique 17-character alphanumeric code identifying the motor vehicle."],
        ["RAG Assistant", "Retrieval-Augmented Generation AI system querying live PostgreSQL database vector embeddings to answer operational questions accurately."],
        ["Stock Movement", "Immutable ledger entry recording addition (in), consumption (out), or physical audit adjustments of inventory parts."],
        ["Estimate / Quote", "Formal pre-repair cost quotation requiring explicit customer sign-off before parts and labor are committed."],
        ["RBAC", "Role-Based Access Control; security mechanism restricting system features based on user roles (Admin, Manager, Receptionist, Mechanic, Customer)."],
        ["Atomic F() Expression", "Database-level atomic operation that increments or decrements field values directly on the database engine, avoiding race conditions."],
        ["Express Intake", "Fast-track vehicle check-in screen that creates Customer, Vehicle, and Job Card records in a single unified form submission."],
        ["Multi-Point Inspection", "Standardized 15-category vehicle health audit grading components as Good, Warning, or Critical."]
    ]
    create_table(gl_headers, gl_rows, col_widths=[1.8, 4.7])
    doc.add_page_break()

    add_h1("Appendix C: Complete UI Form Field Catalog (All Forms)")
    for form_spec in srs_data.FORM_SPECIFICATIONS:
        add_h2(f"Form: {form_spec['form_name']}")
        add_body(f"Stakeholder Role: {form_spec['role']}  |  URL: {form_spec['url']}", bold_prefix="Access: ")
        add_body(form_spec['purpose'], bold_prefix="Purpose: ")
        
        fc_h = ["Field Name", "Widget Type", "Constraints & Validation", "Status", "Description & Meaning"]
        fc_r = [[f[0], f[1], f[2], f[3], f[4]] for f in form_spec['fields']]
        create_table(fc_h, fc_r, col_widths=[1.2, 1.1, 1.5, 0.8, 2.1], header_bg="1E3A8A")
        doc.add_paragraph().paragraph_format.space_after = Pt(4)

    doc.add_page_break()

    add_h1("Appendix D: Requirements Traceability Matrix")
    add_body("The matrix below maps Functional Requirements (FR) to Use Cases (UC) and Test Verification Cases (TC):")
    rtm_headers = ["Req ID", "Requirement Description", "Use Case", "Test Case ID", "Verification Method"]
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
    create_table(rtm_headers, rtm_rows, col_widths=[0.6, 2.4, 0.7, 1.0, 1.8])

    add_h1("Appendix E: To Be Determined (TBD) & Strategic Roadmap")
    tbd_headers = ["Item ID", "Domain Area", "Pending Decision / Requirement Description", "Responsible Owner"]
    tbd_rows = [
        ["TBD-01", "Online Payments", "Integration of automated payment gateways (Stripe / SSLCommerz / bKash) into Customer Portal.", "Workshop Owner"],
        ["TBD-02", "SMS Notifications", "Automated SMS dispatch on job status transitions via telecom gateway.", "Service Manager"],
        ["TBD-03", "OBD-II Telematics", "Direct import of Diagnostic Trouble Codes (DTC) via Bluetooth OBD-II scanner into Inspection records.", "Tech Lead"],
        ["TBD-04", "Mobile Native App", "Native React Native or Flutter mobile apps for technicians and customers.", "Engineering Lead"]
    ]
    create_table(tbd_headers, tbd_rows, col_widths=[0.8, 1.4, 3.4, 0.9])

    # Save DOCX
    doc.save(filename)
    print(f"[SUCCESS] Generated Massive SRS DOCX at: {filename}")
    return filename

if __name__ == "__main__":
    build_docx()
