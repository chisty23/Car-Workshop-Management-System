"""
Generates a formal, professional Microsoft Word (.docx) file for the
Software Requirements Specification (SRS) - Car Workshop Management System.
"""
import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    """Sets background color of a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """Sets cell padding in dxa (1 pt = 20 dxa)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table, color="CBD5E1", sz="4", val="single"):
    """Sets borders on table."""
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

def build_docx(filename="Software_Requirements_Specification_Car_Workshop.docx"):
    doc = Document()

    # Page Margins
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

        # Header / Footer
        header = section.header
        hp = header.paragraphs[0]
        hp.text = "Car Workshop Management System | Software Requirements Specification"
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hp.style.font.name = "Arial"
        hp.style.font.size = Pt(8.5)
        hp.style.font.color.rgb = RGBColor(100, 116, 139)

        footer = section.footer
        fp = footer.paragraphs[0]
        fp.text = "Confidential & Proprietary — Automotive Solutions Ltd."
        fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        fp.style.font.name = "Arial"
        fp.style.font.size = Pt(8.5)
        fp.style.font.color.rgb = RGBColor(100, 116, 139)

    # Palette
    c_navy = RGBColor(15, 23, 42)      # #0F172A
    c_blue = RGBColor(30, 58, 138)     # #1E3A8A
    c_cyan = RGBColor(2, 132, 199)     # #0284C7
    c_dark = RGBColor(30, 41, 59)      # #1E293B
    c_muted = RGBColor(100, 116, 139)  # #64748B

    # Helper Styles
    def add_title(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(36)
        p.paragraph_format.space_after = Pt(8)
        run = p.add_run(text)
        run.font.name = "Arial"
        run.font.size = Pt(26)
        run.font.bold = True
        run.font.color.rgb = c_navy
        return p

    def add_subtitle(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(16)
        run = p.add_run(text)
        run.font.name = "Arial"
        run.font.size = Pt(14)
        run.font.color.rgb = c_cyan
        return p

    def add_h1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = "Arial"
        run.font.size = Pt(16)
        run.font.bold = True
        run.font.color.rgb = c_blue
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = "Arial"
        run.font.size = Pt(12.5)
        run.font.bold = True
        run.font.color.rgb = c_navy
        return p

    def add_h3(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = "Arial"
        run.font.size = Pt(11)
        run.font.bold = True
        run.font.color.rgb = c_blue
        return p

    def add_body(text, bold_prefix=None, italic=False):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            r_b = p.add_run(bold_prefix)
            r_b.font.name = "Calibri"
            r_b.font.size = Pt(10.5)
            r_b.font.bold = True
            r_b.font.color.rgb = c_navy
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(10.5)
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
            r_b.font.size = Pt(10.5)
            r_b.font.bold = True
            r_b.font.color.rgb = c_navy
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(10.5)
        run.font.color.rgb = c_dark
        return p

    def create_styled_table(headers, rows, col_widths=None, header_bg="1E3A8A", zebra=True):
        table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(table, color="CBD5E1")

        # Header
        hdr_cells = table.rows[0].cells
        for idx, title in enumerate(headers):
            hdr_cells[idx].text = title
            set_cell_background(hdr_cells[idx], header_bg)
            set_cell_margins(hdr_cells[idx], top=120, bottom=120, left=150, right=150)
            p = hdr_cells[idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in p.runs:
                run.font.name = "Arial"
                run.font.size = Pt(9.5)
                run.font.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)

        # Rows
        for r_idx, row_data in enumerate(rows):
            row_cells = table.rows[r_idx + 1].cells
            bg_color = "F8FAFC" if (r_idx % 2 == 0 and zebra) else "FFFFFF"
            for c_idx, val in enumerate(row_data):
                row_cells[c_idx].text = str(val)
                set_cell_background(row_cells[c_idx], bg_color)
                set_cell_margins(row_cells[c_idx], top=100, bottom=100, left=150, right=150)
                p = row_cells[c_idx].paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                for run in p.runs:
                    run.font.name = "Calibri"
                    run.font.size = Pt(9.5)
                    run.font.color.rgb = c_dark

        if col_widths:
            for row in table.rows:
                for idx, w in enumerate(col_widths):
                    row.cells[idx].width = Inches(w)

        doc.add_paragraph().paragraph_format.space_after = Pt(6)
        return table

    # ─── 1. COVER PAGE ──────────────────────────────────────────────────────
    add_title("Software Requirements Specification")
    add_subtitle("Car Workshop Management System (CWMS)")
    
    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.paragraph_format.space_before = Pt(12)
    p_meta.paragraph_format.space_after = Pt(24)
    r_meta = p_meta.add_run("Version 1.0  |  Status: Approved Baseline\nStandard IEEE Std 830-1998 Conforming Specification")
    r_meta.font.name = "Arial"
    r_meta.font.size = Pt(11)
    r_meta.font.color.rgb = c_muted

    p_author = doc.add_paragraph()
    p_author.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_author.paragraph_format.space_before = Pt(36)
    r_auth = p_author.add_run(
        "Prepared by: Lead Systems Architect & Requirements Engineering Team\n"
        "Organization: Automotive Solutions Ltd.\n"
        "Date of SRS Creation: August 20, 2026\n"
        "Target Platform: Python 3.12 / Django 6.0 / PostgreSQL 16"
    )
    r_auth.font.name = "Calibri"
    r_auth.font.size = Pt(10.5)
    r_auth.font.color.rgb = c_dark

    doc.add_page_break()

    # ─── REVISION HISTORY ───────────────────────────────────────────────────
    add_h1("Revision History")
    rev_headers = ["Author / Role", "Date", "Reason For Changes", "Version", "Approval Date"]
    rev_rows = [
        ["Lead Systems Architect", "2026-08-15", "Initial Requirements Baseline & Architecture Breakdown", "0.1", "2026-08-16"],
        ["Business Analyst / Tech Writer", "2026-08-18", "Incorporated Customer Portal, AI RAG Assistant, & Billing Models", "0.9", "2026-08-19"],
        ["QA Lead & Product Owner", "2026-08-20", "Final Stakeholder Review & Baseline Sign-Off", "1.0", "2026-08-20"],
    ]
    create_styled_table(rev_headers, rev_rows, col_widths=[1.5, 0.9, 2.5, 0.6, 1.0])

    # ─── TABLE OF CONTENTS SUMMARY ──────────────────────────────────────────
    add_h1("Table of Contents Summary")
    toc_p = doc.add_paragraph()
    toc_p.paragraph_format.line_spacing = 1.2
    toc_p.paragraph_format.space_after = Pt(12)
    toc_runs = [
        ("1. Introduction\n", True),
        ("   1.1 Purpose  |  1.2 Document Conventions  |  1.3 Intended Audience  |  1.4 Product Scope  |  1.5 References\n", False),
        ("2. Overall Description\n", True),
        ("   2.1 Product Perspective  |  2.2 Product Functions  |  2.3 User Classes & Characteristics  |  2.4 Operating Environment  |  2.5 Design & Constraints  |  2.6 User Documentation  |  2.7 Assumptions & Dependencies\n", False),
        ("3. External Interface Requirements\n", True),
        ("   3.1 User Interfaces  |  3.2 Hardware Interfaces  |  3.3 Software Interfaces  |  3.4 Communications Interfaces\n", False),
        ("4. Domain Model (Database & Entity Relationships)\n", True),
        ("5. System Features (Detailed Structured Use Cases)\n", True),
        ("   5.1 UC-01: Book & Check-In Service Appointment  |  5.2 UC-02: Create & Allocate Job Card\n   5.3 UC-03: Perform Technical Vehicle Inspection  |  5.4 UC-04: Generate & Approve Cost Estimate\n   5.5 UC-05: Job Card Execution & Parts Requisition  |  5.6 UC-06: Finalize Invoice & Record Payment\n   5.7 UC-07: Inventory Stock Movements & Thresholds  |  5.8 UC-08: AI RAG Assistant Operational Queries\n   5.9 UC-09: Customer Portal Vehicle Tracking\n", False),
        ("6. Other Nonfunctional Requirements\n", True),
        ("   6.1 Performance Requirements  |  6.2 Safety Requirements  |  6.3 Security Requirements (RBAC, CSRF, XSS)  |  6.4 Software Quality Attributes\n", False),
        ("7. Other Requirements\n", True),
        ("   7.1 Database & Concurrency  |  7.2 Backup & Disaster Recovery  |  7.3 Localization\n", False),
        ("Appendices\n", True),
        ("   Appendix A: Domain Glossary  |  Appendix B: Analysis Models (State Machines)  |  Appendix C: Field Specifications  |  Appendix D: To Be Determined (TBD) List", False)
    ]
    for text, bold in toc_runs:
        r = toc_p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(10)
        r.font.bold = bold
        r.font.color.rgb = c_navy if bold else c_dark

    doc.add_page_break()

    # ─── 1. INTRODUCTION ────────────────────────────────────────────────────
    add_h1("1. Introduction")
    add_h2("1.1 Purpose")
    add_body(
        "This Software Requirements Specification (SRS) formally specifies the complete functional, "
        "non-functional, and interface requirements for the Car Workshop Management System (CWMS) v1.0. "
        "The system standardizes automotive service shop operations including booking, vehicle reception, "
        "multi-point diagnostic inspection, work order management, atomic spare parts tracking, customer "
        "quotations, invoicing, business analytics, and an integrated Retrieval-Augmented Generation (RAG) AI assistant."
    )

    add_h2("1.2 Document Conventions")
    add_bullet("Functional requirements are designated with FR-xx; Non-Functional requirements with NFR-xx.", "Requirement Identifiers: ")
    add_bullet("Structured use cases are indexed using UC-xx; stakeholder roles are identified with S-xx.", "Use Case Indexing: ")
    add_bullet("Requirement priority follows MoSCoW standards (MUST, SHOULD, COULD, WON'T).", "Prioritization: ")

    add_h2("1.3 Intended Audience and Reading Suggestions")
    add_body("This document is tailored for project managers, technical leads, software engineers, QA teams, workshop executives, and automotive service staff.")
    
    stk_headers = ["ID", "Stakeholder Group", "Operational Description & Suggested Focus"]
    stk_rows = [
        ["S-1", "Workshop Owner / Client", "Validates business workflows, financial logic, revenue analytics, and billing integrity."],
        ["S-2", "Development Team", "Focuses on Section 3 (Interfaces), Section 4 (Domain Model), Section 5 (Use Cases), and Appendices B/C."],
        ["S-3", "QA & Testing Team", "Derives test plans, boundary conditions, exception paths, and automation test suites from Section 5."],
        ["S-4", "Project Manager / BA", "Verifies milestone deliveries, sprint scope, resource boundaries, and system constraints."],
        ["S-5", "Workshop Staff / Users", "Reviews standard operational flows, UI field specifications, and Customer Portal features."]
    ]
    create_styled_table(stk_headers, stk_rows, col_widths=[0.6, 1.8, 4.1])

    add_h2("1.4 Product Scope")
    add_body(
        "The Car Workshop Management System provides a comprehensive digital operating platform designed to "
        "eliminate paperwork, reduce vehicle turnaround time, eliminate stock shrinkage, and improve customer satisfaction."
    )
    add_bullet("Zero-loss end-to-end tracking: Appointment -> Check-In -> Inspection -> Estimate -> Job Card -> Parts Allocation -> Invoice -> Vehicle Delivery.", "Unified Lifecycle: ")
    add_bullet("Eliminates inventory race conditions via Django atomic F() expressions and reorder alerts.", "Stock Integrity: ")
    add_bullet("Dedicated Customer Portal for self-service job tracking, estimate digital approval, and receipt downloads.", "Customer Transparency: ")
    add_bullet("Semantic AI Assistant querying real-time database vectors for instantaneous technician decision support.", "Operational AI: ")

    add_h2("1.5 References")
    add_bullet("IEEE Std 830-1998: IEEE Recommended Practice for Software Requirements Specifications.")
    add_bullet("Django 6.0 Web Framework Documentation & Django REST Framework Guidelines.")
    add_bullet("PostgreSQL 16 Enterprise Relational Database Manual (ACID Concurrency Standards).")
    add_bullet("OWASP Top 10 Web Application Security Vulnerabilities (2025/2026 Edition).")
    add_bullet("OpenRouter / OpenAI Vector Embeddings and RAG Architecture Guidelines.")

    doc.add_page_break()

    # ─── 2. OVERALL DESCRIPTION ─────────────────────────────────────────────
    add_h1("2. Overall Description")
    add_h2("2.1 Product Perspective")
    add_body(
        "The Car Workshop Management System is a centralized, web-based platform built on Django's Model-View-Template "
        "(MVT) architecture. It connects front-desk reception, workshop floor mechanics, parts inventory managers, "
        "and customers through a secure, responsive dark-glassmorphism user interface."
    )

    add_h2("2.2 Product Functions")
    add_bullet("Granular access provisioning across Admin, Manager, Receptionist, Mechanic, and Customer tiers.", "Authentication & RBAC: ")
    add_bullet("Comprehensive profiles with VIN/chassis numbers, engine specs, plate numbers, and full historical logs.", "Customer & Vehicle Profiling: ")
    add_bullet("Calendar scheduling with automated queue transitions to physical vehicle check-in.", "Appointments & Queue: ")
    add_bullet("6-stage lifecycle (pending -> in_progress -> waiting_parts -> completed -> delivered -> cancelled) with immutable audit logs.", "Job Card Management: ")
    add_bullet("Pre-repair health audit covering brakes, tyres, battery, suspension, fluids, and odometer.", "Multi-Point Inspection: ")
    add_bullet("Itemized parts and labor quotations requiring customer authorization before execution.", "Quotations & Estimates: ")
    add_bullet("Real-time ledger tracking, automated cost evaluation, and atomic stock deductions.", "Inventory Tracking: ")
    add_bullet("Automated labor/parts calculation, tax percentages, discount handling, and print receipts.", "Billing & Invoicing: ")
    add_bullet("Real-time revenue metrics, mechanic efficiency metrics, inventory turnover, and Google News feeds.", "Executive Analytics: ")
    add_bullet("Natural language queries over live workshop database vector embeddings.", "AI RAG Assistant: ")

    add_h2("2.3 User Classes and Characteristics")
    uc_headers = ["ID", "User Class", "Description & Key Operational Permissions"]
    uc_rows = [
        ["U-1", "System Administrator", "Full superuser access: system configuration, user provisioning, audit inspection, and backups."],
        ["U-2", "Workshop Manager", "Floor management: mechanic dispatching, high-value estimate authorization, and financial reports."],
        ["U-3", "Receptionist / Advisor", "Front desk: appointment booking, vehicle check-in, job card initialization, invoice generation, payment collection."],
        ["U-4", "Mechanic / Technician", "Floor execution: multi-point inspection checklists, repair notes, and spare parts requisition."],
        ["U-5", "Customer (Owner)", "Self-service portal: live repair status tracking, online estimate approval/rejection, invoice downloads."]
    ]
    create_styled_table(uc_headers, uc_rows, col_widths=[0.6, 1.8, 4.1])

    add_h2("2.4 Operating Environment")
    add_bullet("Linux (Ubuntu LTS 22.04 / 24.04), Windows Server 2022.", "Server Operating System: ")
    add_bullet("Python 3.12+, Django 6.0.6, Django REST Framework.", "Backend Framework: ")
    add_bullet("PostgreSQL 15+ (Production) with ACID compliance; SQLite3 for test/CI.", "Relational Database: ")
    add_bullet("Google Chrome 120+, Firefox 120+, Safari 17+, Edge 120+ (Desktop & Mobile).", "Client Browsers: ")
    add_bullet("HTTPS over TCP port 443 with TLS 1.3 encryption.", "Network Protocol: ")

    add_h2("2.5 Design and Implementation Constraints")
    add_bullet("All stock level updates must execute atomically via Django F() expressions inside database transactions.", "Atomic Concurrency: ")
    add_bullet("All mutating endpoints protected with Django CSRF tokens and @role_required access decorators.", "Security Isolation: ")
    add_bullet("Chatbot includes local hash-matching vector fallback in case external LLM APIs experience latency.", "AI Fault Tolerance: ")

    add_h2("2.6 User Documentation")
    add_body("Role-specific PDF User Manuals, interactive inline FAQ for Customer Portal, and System Administration Runbooks are delivered alongside the application.")

    add_h2("2.7 Assumptions and Dependencies")
    add_bullet("Workshop floor is equipped with stable Wi-Fi connectivity and mobile tablet terminals for mechanics.")
    add_bullet("Relies on OpenRouter / OpenAI API availability for real-time generative chat assistance.")

    doc.add_page_break()

    # ─── 3. EXTERNAL INTERFACES & 4. DOMAIN MODEL ───────────────────────────
    add_h1("3. External Interface Requirements")
    add_h2("3.1 User Interfaces")
    add_body(
        "The web interface adheres to a Dark Theme design system with glassmorphism visual variables "
        "(deep navy background #0F172A, translucent cards with backdrop blur, cyan accent highlights). "
        "Standardized reusable templates (module_list.html, module_form.html) ensure consistent pagination, "
        "live search, and mobile responsiveness. Dedicated print stylesheets (@media print) format clean A4 receipts."
    )
    add_h2("3.2 Hardware Interfaces")
    add_body("Compatible with standard USB/network laser printers, ESC/POS thermal receipt printers, and USB/Bluetooth barcode scanners for part lookups.")
    add_h2("3.3 Software & Communications Interfaces")
    add_bullet("PostgreSQL 16 database connection via psycopg3 adapter with pooling.", "Database: ")
    add_bullet("OpenRouter / OpenAI REST API integration over HTTPS for LLM completions.", "AI Gateway: ")
    add_bullet("Google News Automotive RSS feed integration cached with 15-minute TTL.", "External Feeds: ")
    add_bullet("Enforced TLS 1.3 HTTPS encryption for all HTTP communications.", "Security Protocol: ")

    add_h1("4. Domain Model (Database Entity Architecture)")
    add_body("The relational schema is modularized into distinct Django domain applications:")
    
    dom_headers = ["Entity Name", "Key Database Attributes", "Cardinality & Relationships"]
    dom_rows = [
        ["User", "id, username, email, role (5 tiers), is_staff, is_active", "1-to-Many JobCards (assigned mechanic), 1-to-1 Customer (portal user)"],
        ["Customer", "id, full_name, phone_number, email, address, created_at", "1-to-Many Vehicles, 1-to-Many Appointments, 1-to-1 User"],
        ["Vehicle", "id, registration_number, brand, model_name, year, VIN, fuel_type", "Many-to-1 Customer, 1-to-Many JobCards"],
        ["Appointment", "id, appointment_number, appointment_date, status, reason", "Many-to-1 Customer, Many-to-1 Vehicle, 1-to-1 JobCard"],
        ["JobCard", "id, job_number, status (6 states), complaint, diagnosis, cost", "1-to-1 Inspection, 1-to-1 Estimate, 1-to-1 Invoice, 1-to-Many Logs"],
        ["Inspection", "id, odometer, brakes, tyres, battery, suspension, fluids, notes", "1-to-1 JobCard (diagnostic health record)"],
        ["Estimate", "id, estimate_number, parts_total, labor_total, tax, total, status", "1-to-1 JobCard, Many-to-1 Customer (approval gate)"],
        ["Part", "id, part_number, name, quantity_on_hand, reorder_level, unit_cost", "1-to-Many StockMovements, referenced in Invoices & Estimates"],
        ["StockMovement", "id, movement_type (in/out/adj), quantity, reference, created_at", "Many-to-1 Part (atomic F() audit ledger)"],
        ["Invoice", "id, invoice_number, subtotal, tax_amount, total_amount, status, paid_at", "1-to-1 JobCard, 1-to-Many InvoiceLines"],
        ["InvoiceLine", "id, line_type (service/part/manual), description, qty, unit_price, total", "Many-to-1 Invoice"]
    ]
    create_styled_table(dom_headers, dom_rows, col_widths=[1.2, 2.5, 2.8])

    doc.add_page_break()

    # ─── 5. SYSTEM FEATURES (USE CASES) ─────────────────────────────────────
    add_h1("5. System Features (Detailed Structured Use Cases)")
    add_body("All core workflows are structured according to standard IEEE SRS use case specifications.")

    def add_docx_use_case(uc_id, title, brief, trigger, precond, basic_flow, alt_flows, postcond, rules):
        add_h2(f"{uc_id}: {title}")
        
        meta_h = ["Specification Element", "Detailed Requirement Description"]
        meta_r = [
            ["Brief Description", brief],
            ["Business Trigger", trigger],
            ["Preconditions", precond],
        ]
        create_styled_table(meta_h, meta_r, col_widths=[1.8, 4.7], header_bg="0F172A", zebra=False)

        add_h3(f"{uc_id} Basic Execution Flow")
        flow_h = ["Line", "System Actor Action", "System Automated Response"]
        flow_r = [[str(l), a, s] for l, a, s in basic_flow]
        create_styled_table(flow_h, flow_r, col_widths=[0.5, 3.0, 3.0], header_bg="0284C7")

        tail_h = ["Post-Conditions & Rules", "Specification Details"]
        tail_r = [
            ["Post Condition", postcond],
            ["Alternate Flows", alt_flows],
            ["Business Rules", rules]
        ]
        create_styled_table(tail_h, tail_r, col_widths=[1.8, 4.7], header_bg="0F172A", zebra=False)

    # UC-01
    add_docx_use_case(
        "UC-01", "Book and Check-In Service Appointment",
        "Allows a Customer or Receptionist to schedule a vehicle service visit and execute front-desk intake upon arrival.",
        "Vehicle owner requests scheduled maintenance or arrives at workshop intake bay.",
        "Customer and Vehicle profiles exist or are created during intake; user is authenticated.",
        [
            (1, "Receptionist navigates to /appointments/create/ and inputs Customer, Vehicle, date/time, and complaint.", "System validates slot availability, generates unique appointment_number (APT-YYYYMMDD-XXX), and sets status to Scheduled."),
            (2, "Customer arrives on appointment date. Receptionist clicks [Check-In Vehicle] from Today's Queue.", "System updates appointment status to Checked-In, initializes a draft Job Card, and redirects to Job Card editor.")
        ],
        "AF-01: Walk-In Customer without appointment -> Receptionist clicks Quick Intake and directly spawns Job Card.\nAF-02: Customer cancels appointment -> System prompts for cancellation reason and logs status Cancelled.",
        "Appointment status updated to Checked-In; corresponding Job Card created in Pending state.",
        "BR-01: An appointment cannot be booked in the past.\nBR-02: A vehicle can have only one active scheduled appointment at a time."
    )

    # UC-02
    add_docx_use_case(
        "UC-02", "Create and Allocate Job Card",
        "Formalizes work order, assigns qualified technician, captures diagnostic complaints, and sets delivery date.",
        "Vehicle is checked into workshop for repair execution.",
        "Customer and Vehicle exist; user possesses Receptionist, Manager, or Admin role.",
        [
            (1, "User opens /jobcards/create/ and selects Customer.", "System dynamically filters Vehicle dropdown to only show customer-owned vehicles."),
            (2, "User selects Vehicle, primary services, assigns Mechanic, and inputs complaint.", "System validates vehicle ownership, generates unique job_number (JOB-YYYYMM-XXXX), and logs status pending."),
            (3, "System submits form and records initial status log.", "Notification is dispatched to the assigned mechanic's workbench queue.")
        ],
        "AF-01: Selected vehicle does not belong to chosen customer -> System raises validation error blocking form submission.",
        "Job Card is persisted in 'pending' status; audit log recorded in JobCardStatusLog.",
        "BR-03: Job numbers must follow sequential pattern JOB-YYYYMM-XXXX.\nBR-04: Assigned user must have mechanic role."
    )

    doc.add_page_break()

    # UC-03
    add_docx_use_case(
        "UC-03", "Perform Technical Vehicle Inspection",
        "Assigned mechanic conducts a comprehensive multi-point diagnostic check before physical teardown.",
        "Mechanic accepts assigned Job Card and begins vehicle evaluation.",
        "Job Card is assigned to authenticated mechanic and in pending/in_progress state.",
        [
            (1, "Mechanic clicks [Start Inspection] on assigned Job Card.", "System presents digital checklist (Brakes, Tyres, Battery, Suspension, Fluids, Odometer)."),
            (2, "Mechanic inputs current odometer, grades component health (Good/Warning/Critical), and saves.", "System validates data, creates/updates 1-to-1 Inspection record, computes health score, and updates Job Card.")
        ],
        "AF-01: Critical safety defect discovered -> System flags Job Card with high-priority safety alert banner.",
        "Inspection report permanently attached to Job Card and accessible to Service Manager and Customer.",
        "BR-05: Odometer reading cannot be lower than previously recorded vehicle odometer value."
    )

    # UC-04
    add_docx_use_case(
        "UC-04", "Generate and Approve Cost Estimate",
        "Service Manager compiles parts and labor quotation for customer review and digital approval.",
        "Technical inspection identifies repair requirements with associated cost implications.",
        "Job Card and Inspection completed; parts catalog priced.",
        [
            (1, "Manager creates Estimate referencing Job Card and inspection findings.", "System pre-fills customer details and computes parts_total, labor_total, taxes, and grand total."),
            (2, "Manager marks status as 'Sent' to dispatch estimate to Customer Portal.", "System generates estimate_number (EST-YYYYMM-XXXX) and displays estimate on Customer Dashboard."),
            (3, "Customer reviews line items on portal and clicks [Approve Estimate].", "System records approved_at timestamp, sets status to Approved, and transitions Job Card to in_progress.")
        ],
        "AF-01: Customer rejects estimate with feedback -> Manager revises line items and resubmits updated Estimate.",
        "Estimate marked Approved; mechanic workbench unlocked for inventory part requisition.",
        "BR-06: No parts can be disbursed from inventory without an Approved Estimate or Manager override."
    )

    # UC-05
    add_docx_use_case(
        "UC-05", "Job Card Execution & Parts Requisition",
        "Mechanic performs repair work, logs progress notes, and requests spare parts from stock.",
        "Approved Job Card is active on the workshop floor.",
        "Job Card in_progress; requested spare parts in stock.",
        [
            (1, "Mechanic requests required parts from inventory via Job Card interface.", "System verifies available quantity_on_hand for each requested SKU."),
            (2, "Storekeeper/Mechanic confirms issuance.", "System executes atomic StockMovement (out), decrements stock via F() expressions, and attaches parts to job lines."),
            (3, "Mechanic completes physical repairs, enters work notes, and clicks [Mark Completed].", "System transitions status to completed, logs timestamp in JobCardStatusLog, and notifies Billing.")
        ],
        "AF-01: Part out of stock -> System transitions Job Card status to waiting_parts and alerts procurement.",
        "Job Card status is 'completed'; stock levels accurately updated in database.",
        "BR-07: Stock movements must be atomic to prevent race conditions during concurrent requisitions."
    )

    doc.add_page_break()

    # UC-06, UC-08, UC-09
    add_docx_use_case(
        "UC-06", "Finalize Invoice and Process Payment",
        "Receptionist aggregates billable services and parts, applies discounts/tax, and collects payment.",
        "Job Card reaches 'completed' status and vehicle is ready for pickup.",
        "Job Card is completed; invoice not yet settled.",
        [
            (1, "Receptionist clicks [Generate Invoice] on completed Job Card.", "System compiles InvoiceLines from services and consumed parts, calculating subtotal and taxes."),
            (2, "Receptionist reviews totals and clicks [Issue Invoice].", "System creates invoice_number (INV-YYYYMM-XXXX) and sets status to issued."),
            (3, "Customer pays via Cash/Card; Receptionist records transaction.", "System sets invoice status to paid, records paid_at timestamp, and updates Job Card to delivered."),
            (4, "Receptionist prints official tax receipt.", "System renders print-optimized A4 receipt layout.")
        ],
        "AF-01: Billing dispute -> Manager voids invoice and issues revised billing.",
        "Invoice status is 'paid'; Job Card status is 'delivered'; financial analytics updated.",
        "BR-08: Paid invoices are immutable and cannot be deleted or modified."
    )

    add_docx_use_case(
        "UC-08", "AI RAG Assistant Operational Intelligence",
        "Staff interacts with embedded AI to query job progress, inventory, and diagnostic knowledge.",
        "User enters natural language question in chat drawer (e.g., 'What parts are needed for JOB-0042?').",
        "User authenticated; RAG knowledge embeddings synchronized via database signals.",
        [
            (1, "User sends chat query via sidebar widget.", "JavaScript client asynchronously POSTs message to /chatbot/api/query/."),
            (2, "Retrieval engine extracts intent and queries KnowledgeDocument vector embeddings.", "System builds factual grounded context from live database records."),
            (3, "System prompts LLM (OpenRouter/OpenAI) and returns streaming markdown response.", "User views grounded, context-accurate answer within 2 seconds.")
        ],
        "AF-01: External LLM API timeout -> System falls back gracefully to local text-match retrieval.",
        "Interaction recorded in ChatHistory; user receives accurate answer.",
        "BR-09: AI Assistant responses must strictly adhere to database ground truth."
    )

    add_docx_use_case(
        "UC-09", "Customer Portal Vehicle Tracking",
        "Authenticated vehicle owner logs in to monitor live repair progress, approve quotes, and view history.",
        "Customer accesses workshop web portal from personal phone or PC.",
        "Customer possesses activated account linked to Customer record via portal_user.",
        [
            (1, "Customer logs in at /accounts/login/.", "System detects customer role and redirects to /accounts/customer-dashboard/."),
            (2, "Customer opens 'My Active Repairs'.", "System renders visual progress stepper (Inspection -> In Progress -> Quality Check -> Ready for Pickup)."),
            (3, "Customer downloads PDF of past service history.", "System compiles downloadable summary of all historical jobs and replaced parts.")
        ],
        "AF-01: Customer password reset -> System dispatches secure one-time reset link via email.",
        "Customer successfully accesses real-time repair information.",
        "BR-10: Customers can only view data linked to their own vehicle records."
    )

    doc.add_page_break()

    # ─── 6. NON-FUNCTIONAL REQUIREMENTS ─────────────────────────────────────
    add_h1("6. Other Nonfunctional Requirements")
    nfr_headers = ["Category", "Specification Details & Metrics", "Verification Method"]
    nfr_rows = [
        ["6.1 Performance", "• Page load time: < 800 ms under 50 concurrent staff users.\n• Database query optimization via select_related and prefetch_related.\n• AI RAG stream initiation: < 2.5 seconds.\n• Analytics dashboard rendering: < 1.5 seconds across 10,000+ historical records.", "Automated Locust load testing & Django Debug Toolbar profiler."],
        ["6.2 Safety", "• Printed inspection sheets must include high-voltage EV battery and hoist safety warnings.\n• Safety-critical inspection items (e.g. brakes < 2mm) cannot be purged from audit history.", "Physical workshop audit & QA sign-off."],
        ["6.3 Security", "• Strict RBAC across 5 roles using @role_required decorators.\n• CSRF tokens mandatory on all form mutations and AJAX calls.\n• Passwords hashed via PBKDF2-SHA256 (or Argon2).\n• SQL injection prevention via Django ORM parameterized queries.\n• Customer horizontal data isolation via tenant query filters.", "OWASP ZAP vulnerability scan & automated security unit tests."],
        ["6.4 Quality Attributes", "• Availability: 99.9% uptime during operational hours (07:00-20:00).\n• Reliability: Transactional integrity (@transaction.atomic) preventing orphan records.\n• Maintainability: Modular architecture across 9 domain apps.\n• Usability: High-contrast Dark Mode UI designed for shop-floor tablets.", "Uptime monitoring & automated CI test suite coverage > 85%."]
    ]
    create_styled_table(nfr_headers, nfr_rows, col_widths=[1.3, 3.8, 1.4])

    # ─── 7. OTHER REQUIREMENTS ──────────────────────────────────────────────
    add_h1("7. Other Requirements")
    add_bullet("PostgreSQL 15+ engine with ACID compliance and serialized atomic F() updates for stock management.", "7.1 Database & Concurrency: ")
    add_bullet("Automated daily pg_dump database snapshots at 00:00 with 30-day retention; RPO <= 24h, RTO <= 1h.", "7.2 Disaster Recovery: ")
    add_bullet("System time standardized on Asia/Dhaka (UTC+6); dynamic currency formatting ($ / ৳ / €).", "7.3 Timezone & Localization: ")

    # ─── APPENDICES ─────────────────────────────────────────────────────────
    add_h1("Appendix A: Glossary")
    gl_headers = ["Term", "Definition"]
    gl_rows = [
        ["Job Card", "Primary operational work order capturing customer complaints, assigned technician, inspection checklist, parts consumed, and labor fees."],
        ["VIN / Chassis No.", "Vehicle Identification Number; unique 17-character alphanumeric code identifying the motor vehicle."],
        ["RAG Assistant", "Retrieval-Augmented Generation AI system querying live PostgreSQL database vector embeddings to answer operational questions accurately."],
        ["Stock Movement", "Immutable ledger entry recording addition (in), consumption (out), or physical audit adjustments of inventory parts."],
        ["Estimate / Quote", "Formal pre-repair cost quotation requiring explicit customer sign-off before parts and labor are committed."],
        ["RBAC", "Role-Based Access Control; security mechanism restricting system features based on user roles (Admin, Manager, Receptionist, Mechanic, Customer)."]
    ]
    create_styled_table(gl_headers, gl_rows, col_widths=[1.8, 4.7])

    add_h1("Appendix C: Interface Field Specifications")
    fc_headers = ["Field Name", "Type / Widget", "Constraints & Validation", "Editable / Auto", "Description / Handler"]
    fc_rows = [
        ["Job Number", "Text Label", "Unique format JOB-YYYYMM-XXXX", "Auto-Filled", "Generated upon creation via sequence counter."],
        ["Customer", "Searchable Select", "Required, Foreign Key to Customer", "Editable", "OnChange filters vehicle dropdown dynamically."],
        ["Vehicle", "Select Dropdown", "Required, Foreign Key to Vehicle", "Editable", "Dynamic AJAX filter based on selected customer."],
        ["Assigned Mechanic", "Select Dropdown", "Foreign Key to User (role=mechanic)", "Editable", "Assigns primary technician."],
        ["Status", "Select Dropdown", "Choices: pending, in_progress, etc.", "Role-restricted", "Triggers JobCardStatusLog entry."],
        ["Complaint", "Textarea", "Max 2,000 characters", "Editable", "Initial issue stated by customer."],
        ["Diagnosis", "Textarea", "Max 4,000 characters", "Editable", "Technician diagnostic findings."],
        ["Estimated Cost", "Decimal Field", "Min 0.00, Max 999,999.99", "Editable", "Initial cost approximation."],
        ["Estimated Delivery", "Datepicker", "Must be >= Current Date", "Editable", "Target completion date."]
    ]
    create_styled_table(fc_headers, fc_rows, col_widths=[1.1, 1.1, 1.6, 1.0, 1.7])

    add_h1("Appendix D: To Be Determined (TBD) List")
    tbd_headers = ["Item ID", "Domain Area", "Pending Decision / Requirement Description", "Responsible Owner"]
    tbd_rows = [
        ["TBD-01", "Online Payments", "Integration of automated payment gateways (Stripe / SSLCommerz / bKash) into Customer Portal.", "Workshop Owner"],
        ["TBD-02", "SMS Notifications", "Automated SMS dispatch on job status transitions via telecom gateway.", "Service Manager"],
        ["TBD-03", "OBD-II Telematics", "Direct import of Diagnostic Trouble Codes (DTC) via Bluetooth OBD-II scanner into Inspection records.", "Tech Lead"]
    ]
    create_styled_table(tbd_headers, tbd_rows, col_widths=[0.8, 1.4, 3.4, 0.9])

    # Save
    doc.save(filename)
    print(f"[SUCCESS] Generated SRS Word document at: {filename}")

if __name__ == "__main__":
    output_docx = os.path.join(os.path.dirname(__file__), "Software_Requirements_Specification_Car_Workshop.docx")
    build_docx(output_docx)
