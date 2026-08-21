"""
Car Workshop Management System — Project Overview PDF Generator
Generates a professional, multi-page PDF documenting the entire system end-to-end.
"""
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, HRFlowable, ListFlowable, ListItem
)
from reportlab.pdfgen import canvas


# ─── Numbered Canvas (header/footer on every page) ──────────────────────────

class NumberedCanvas(canvas.Canvas):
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
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))
        pw = 8.5 * inch

        # Header (skip cover page)
        if self._pageNumber > 1:
            self.drawString(36, 11 * inch - 28,
                            "Car Workshop Management System — Project Overview")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(36, 11 * inch - 32, pw - 36, 11 * inch - 32)

        # Footer
        self.drawString(36, 28,
                        "Confidential & Proprietary — Car Workshop Management System")
        self.drawRightString(pw - 36, 28,
                             f"Page {self._pageNumber} of {page_count}")
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(36, 40, pw - 36, 40)
        self.restoreState()


# ─── Palette ─────────────────────────────────────────────────────────────────

C_PRIMARY    = colors.HexColor("#1E293B")
C_SECONDARY  = colors.HexColor("#0284C7")
C_ACCENT     = colors.HexColor("#0F766E")
C_BG_LIGHT   = colors.HexColor("#F8FAFC")
C_BORDER     = colors.HexColor("#E2E8F0")
C_TEXT_DARK   = colors.HexColor("#0F172A")
C_TEXT_MID    = colors.HexColor("#475569")
C_SUCCESS     = colors.HexColor("#16A34A")
C_WARNING     = colors.HexColor("#D97706")
C_INFO_BG     = colors.HexColor("#EFF6FF")
C_INFO_BORDER = colors.HexColor("#BFDBFE")
C_TIP_BG      = colors.HexColor("#F0FDF4")
C_TIP_BORDER  = colors.HexColor("#BBF7D0")


# ─── Styles ──────────────────────────────────────────────────────────────────

def get_styles():
    base = getSampleStyleSheet()
    s = {}

    s['title'] = ParagraphStyle('DocTitle', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=28, leading=34,
        textColor=C_PRIMARY, spaceAfter=4)

    s['subtitle'] = ParagraphStyle('DocSubtitle', parent=base['Normal'],
        fontName='Helvetica', fontSize=13, leading=17,
        textColor=C_SECONDARY, spaceAfter=16)

    s['h1'] = ParagraphStyle('H1', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=16, leading=20,
        textColor=C_PRIMARY, spaceBefore=20, spaceAfter=8, keepWithNext=True)

    s['h2'] = ParagraphStyle('H2', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=12, leading=16,
        textColor=C_ACCENT, spaceBefore=14, spaceAfter=6, keepWithNext=True)

    s['h3'] = ParagraphStyle('H3', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=10, leading=14,
        textColor=C_PRIMARY, spaceBefore=10, spaceAfter=4, keepWithNext=True)

    s['body'] = ParagraphStyle('Body', parent=base['Normal'],
        fontName='Helvetica', fontSize=9.5, leading=14,
        textColor=C_TEXT_DARK, spaceAfter=5)

    s['body_sm'] = ParagraphStyle('BodySm', parent=base['Normal'],
        fontName='Helvetica', fontSize=8.5, leading=12,
        textColor=C_TEXT_MID, spaceAfter=4)

    s['bullet'] = ParagraphStyle('Bullet', parent=base['Normal'],
        fontName='Helvetica', fontSize=9, leading=13,
        textColor=C_TEXT_DARK, spaceAfter=2, leftIndent=16, bulletIndent=6)

    s['bullet_bold'] = ParagraphStyle('BulletBold', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=9, leading=13,
        textColor=C_TEXT_DARK, spaceAfter=2, leftIndent=16, bulletIndent=6)

    s['tbl_hdr'] = ParagraphStyle('TblHdr', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=8, leading=11,
        textColor=colors.white)

    s['tbl_cell'] = ParagraphStyle('TblCell', parent=base['Normal'],
        fontName='Helvetica', fontSize=8, leading=11,
        textColor=C_TEXT_DARK)

    s['tbl_cell_b'] = ParagraphStyle('TblCellB', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=8, leading=11,
        textColor=C_PRIMARY)

    s['tbl_cell_sm'] = ParagraphStyle('TblCellSm', parent=base['Normal'],
        fontName='Helvetica', fontSize=7.5, leading=10,
        textColor=C_TEXT_MID)

    s['cover_stat_num'] = ParagraphStyle('CoverNum', parent=base['Normal'],
        fontName='Helvetica-Bold', fontSize=22, leading=26,
        textColor=C_SECONDARY, alignment=TA_CENTER)

    s['cover_stat_lbl'] = ParagraphStyle('CoverLbl', parent=base['Normal'],
        fontName='Helvetica', fontSize=8, leading=10,
        textColor=C_TEXT_MID, alignment=TA_CENTER)

    return s


# ─── Helpers ─────────────────────────────────────────────────────────────────

def make_table(headers, rows, col_widths, s, first_col_bold=True):
    """Create a styled table with header row."""
    data = [[Paragraph(h, s['tbl_hdr']) for h in headers]]
    for row in rows:
        r = []
        for i, cell in enumerate(row):
            style = s['tbl_cell_b'] if (i == 0 and first_col_bold) else s['tbl_cell']
            r.append(Paragraph(str(cell), style))
        data.append(r)

    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), C_PRIMARY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('GRID', (0, 0), (-1, -1), 0.5, C_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, C_BG_LIGHT]),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))
    return t


def info_box(text, s, bg=C_INFO_BG, border=C_INFO_BORDER):
    """Create a colored info/tip box."""
    t = Table([[Paragraph(text, s['body_sm'])]], colWidths=[520])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), bg),
        ('BOX', (0, 0), (-1, -1), 1, border),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    return t


def bullet(text, s, bold_prefix=None):
    """Bullet-point paragraph."""
    if bold_prefix:
        txt = f"<b>{bold_prefix}</b> {text}"
    else:
        txt = text
    return Paragraph(txt, s['bullet'], bulletText='•')


def hr():
    return HRFlowable(width="100%", thickness=1, color=C_BORDER,
                      spaceBefore=6, spaceAfter=6)


# ─── PDF Content Builder ────────────────────────────────────────────────────

def build_pdf(filename):
    doc = SimpleDocTemplate(
        filename, pagesize=letter,
        leftMargin=36, rightMargin=36,
        topMargin=48, bottomMargin=56
    )
    s = get_styles()
    story = []
    W = 540  # usable width

    # =====================================================================
    # COVER PAGE
    # =====================================================================
    story.append(Spacer(1, 80))
    story.append(HRFlowable(width="100%", thickness=3, color=C_SECONDARY, spaceAfter=16))
    story.append(Paragraph("Car Workshop<br/>Management System", s['title']))
    story.append(Paragraph("Complete Project Overview — End to End", s['subtitle']))
    story.append(HRFlowable(width="100%", thickness=1, color=C_BORDER, spaceAfter=20))

    story.append(Paragraph(
        "A <b>full-featured, production-grade</b> web application built with "
        "<b>Django 6.0.6</b> that digitizes every aspect of running an automotive "
        "repair shop — from customer walk-in to final invoice payment — with "
        "<b>5 AI-powered intelligence features</b> layered on top.",
        s['body']
    ))
    story.append(Spacer(1, 14))

    # Tech badge box
    story.append(info_box(
        "<b>Tech Stack:</b> Python · Django 6.0.6 · Django REST Framework · "
        "PostgreSQL · Bootstrap 5 · Chart.js · OpenRouter / OpenAI APIs (GPT-4o-mini)",
        s, bg=C_TIP_BG, border=C_TIP_BORDER
    ))
    story.append(Spacer(1, 20))

    # Stats grid
    stats = [
        ("10", "Django Apps"), ("16", "Models"), ("60+", "Endpoints"),
        ("5", "AI Features"), ("5", "User Roles"), ("8", "Dev Phases"),
    ]
    stat_cells = []
    for num, label in stats:
        cell = [Paragraph(num, s['cover_stat_num']),
                Paragraph(label, s['cover_stat_lbl'])]
        stat_cells.append(cell)

    stat_table = Table([stat_cells], colWidths=[W / 6] * 6)
    stat_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOX', (0, 0), (-1, -1), 1, C_BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, C_BORDER),
        ('BACKGROUND', (0, 0), (-1, -1), C_BG_LIGHT),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(stat_table)
    story.append(PageBreak())

    # =====================================================================
    # TABLE OF CONTENTS
    # =====================================================================
    story.append(Paragraph("Table of Contents", s['h1']))
    story.append(hr())
    toc_items = [
        "1. Architecture at a Glance",
        "2. The 10 Django Apps",
        "3. Complete Data Model (16 Models)",
        "4. URL Structure (60+ Endpoints)",
        "5. The 5 AI Features",
        "6. Security Model & RBAC",
        "7. Frontend & UX",
        "8. Development Phases",
        "9. Business Workflow (End-to-End)",
        "10. Supporting Tools & Documentation",
    ]
    for item in toc_items:
        story.append(Paragraph(item, ParagraphStyle('TOC', parent=s['body'],
            fontSize=11, leading=20, leftIndent=12, textColor=C_PRIMARY)))
    story.append(PageBreak())

    # =====================================================================
    # 1. ARCHITECTURE
    # =====================================================================
    story.append(Paragraph("1. Architecture at a Glance", s['h1']))
    story.append(hr())

    story.append(Paragraph(
        "The application follows the classic Django <b>MVT (Model-View-Template)</b> "
        "pattern, supplemented by custom service layers for AI features and analytics.",
        s['body']
    ))
    story.append(Spacer(1, 6))

    arch_rows = [
        ["Pattern", "Django MVT (Model-View-Template) with custom AI service layers"],
        ["Backend", "Python, Django 6.0.6, Django REST Framework"],
        ["Database", "PostgreSQL (production) / SQLite (testing)"],
        ["Frontend", "Django Templates, Bootstrap 5, Dark Glassmorphism theme, vanilla JS"],
        ["AI Integration", "OpenRouter / OpenAI APIs (GPT-4o-mini)"],
        ["Timezone", "Asia/Dhaka"],
        ["Cache", "Django LocMemCache (15-min TTL for RSS feeds)"],
    ]
    story.append(make_table(["Component", "Technology / Detail"],
                            arch_rows, [100, W - 100], s))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>Module Dependency Flow:</b>", s['body']))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "Accounts (core) → Customers → Vehicles → Appointments → Job Cards → Billing → Reports",
        ParagraphStyle('Flow', parent=s['body'], fontName='Helvetica-Bold',
                       fontSize=9, textColor=C_SECONDARY, leftIndent=10)
    ))
    story.append(Paragraph(
        "Services → Job Cards &nbsp;&nbsp;|&nbsp;&nbsp; Inventory → Billing &nbsp;&nbsp;|&nbsp;&nbsp; "
        "All modules ──→ Chatbot (RAG knowledge base)",
        ParagraphStyle('Flow2', parent=s['body'], fontName='Helvetica',
                       fontSize=8.5, textColor=C_TEXT_MID, leftIndent=10)
    ))
    story.append(Spacer(1, 6))

    # Request flow
    story.append(Paragraph("<b>Request Flow:</b>  "
        "User → Django URL Router → Auth &amp; RBAC Middleware → Django View → "
        "PostgreSQL (ORM) → [Optional: External AI API] → Render Template / Return JSON",
        s['body_sm']
    ))
    story.append(PageBreak())

    # =====================================================================
    # 2. THE 10 DJANGO APPS
    # =====================================================================
    story.append(Paragraph("2. The 10 Django Apps", s['h1']))
    story.append(hr())

    # 2.1 accounts
    story.append(Paragraph("2.1 accounts — Users &amp; Authentication", s['h2']))
    for b in [
        ("Custom User Model", "— extends AbstractUser with a <b>role</b> field"),
        ("5 Roles:", "Admin, Manager, Receptionist, Mechanic, Customer"),
        ("Dashboard Routing", "— each role lands on their own role-specific dashboard"),
        ("@role_required decorator", "— custom view-level access control"),
        ("Auto Groups &amp; Permissions", "— provisioned via post_migrate signal"),
        ("Customer Portal", "— separate portal views for customers to see own data"),
        ("Global Search API", "— JSON endpoint searching across all modules"),
    ]:
        story.append(bullet(b[1], s, bold_prefix=b[0]))
    story.append(Spacer(1, 6))

    # 2.2 customers
    story.append(Paragraph("2.2 customers — Client Management", s['h2']))
    for b in [
        "Stores full_name, phone_number, email, address",
        "portal_user OneToOne link to User for customer portal login",
        "Full CRUD with search; indexed on phone_number and full_name",
    ]:
        story.append(bullet(b, s))
    story.append(Spacer(1, 6))

    # 2.3 vehicles
    story.append(Paragraph("2.3 vehicles — Vehicle Registry", s['h2']))
    for b in [
        "Linked to Customer via ForeignKey (CASCADE)",
        "Tracks: registration_number (unique), brand, model_name, manufacture_year, engine/chassis numbers, color, fuel_type",
        "<b>AI Vehicle Health Score</b> (0–100%) based on age, inspections, maintenance history",
        "Vehicle service history view",
    ]:
        story.append(bullet(b, s))
    story.append(Spacer(1, 6))

    # 2.4 services
    story.append(Paragraph("2.4 services — Service Catalog", s['h2']))
    for b in [
        "Master catalog: code (unique), name, description, standard_price, is_active",
        "Referenced by Job Cards (M2M), Estimates, and Invoice Lines",
    ]:
        story.append(bullet(b, s))
    story.append(Spacer(1, 6))

    # 2.5 appointments
    story.append(Paragraph("2.5 appointments — Booking &amp; Check-In", s['h2']))
    for b in [
        "Auto-generated appointment_number (APT-YYYYMMDD-XXXXXX)",
        "Status workflow: scheduled → confirmed → checked_in → completed → cancelled / no_show",
        "Today's &amp; upcoming appointment views",
        "Check-in flow that auto-creates or links to a Job Card",
    ]:
        story.append(bullet(b, s))
    story.append(Spacer(1, 6))

    # 2.6 jobcards
    story.append(Paragraph("2.6 jobcards — Core Workflow Engine", s['h2']))
    for b in [
        "Auto-generated job_number (JC-YYYYMMDD-XXXXXX)",
        "<b>Status workflow:</b> pending → in_progress → waiting_parts → completed → delivered / cancelled",
        "Linked to: Customer, Vehicle, Mechanic, Services (M2M)",
        "JobCardStatusLog — full audit trail of every status change",
        "<b>Inspection sub-system:</b> 13-point checklist (engine oil, brakes, tires, etc.) with good/warning/critical ratings",
        "Bay assignment: unassigned, bay_1–3, lift_a/b, wash_bay",
        "<b>Kanban board</b> view with drag-and-drop status updates (JSON API)",
        "Validation: vehicle must belong to the selected customer",
        "<b>AI Smart Repair Estimator</b> — parses complaint text to predict labor hours and cost",
        "<b>AI Technical Note Translator</b> — converts mechanic jargon to customer-friendly updates",
    ]:
        story.append(bullet(b, s))
    story.append(Spacer(1, 6))

    # 2.7 inventory
    story.append(Paragraph("2.7 inventory — Parts &amp; Stock", s['h2']))
    for b in [
        "Part: part_number, name, quantity_on_hand, reorder_level, unit_cost",
        "StockMovement: in/out/adjustment — auto-updates stock using atomic F() expressions",
        "Low-stock alerts when quantity_on_hand ≤ reorder_level",
        "<b>AI Inventory Forecaster</b> — predicts days-until-stockout and recommends reorder quantities",
    ]:
        story.append(bullet(b, s))
    story.append(Spacer(1, 6))

    # 2.8 billing
    story.append(Paragraph("2.8 billing — Invoicing &amp; Estimates", s['h2']))
    story.append(Paragraph("<b>Invoices:</b>", s['body']))
    for b in [
        "Auto-generated invoice_number (INV-XXXXXXXXXX), OneToOne with JobCard",
        "InvoiceLine items (service/part/manual) with auto-calculated totals",
        "Status: draft → issued → partially_paid → paid / void",
        "Payment recording with method tracking (cash/card/bank/mobile); print-ready view",
    ]:
        story.append(bullet(b, s))
    story.append(Paragraph("<b>Estimates:</b>", s['body']))
    for b in [
        "Auto-generated estimate_number (EST-YYYYMMDD-XXXXXX)",
        "Status: draft → sent → pending_approval → approved → rejected / expired / converted",
        "Customer can approve/reject via portal; convert approved estimate into Job Card",
    ]:
        story.append(bullet(b, s))
    story.append(Spacer(1, 6))

    # 2.9 reports
    story.append(Paragraph("2.9 reports — Analytics &amp; Intelligence", s['h2']))
    for b in [
        "Revenue &amp; Profit charts (monthly, with Chart.js)",
        "Distribution analytics: services, vehicle brands, mechanic performance",
        "Trend cards: revenue growth, avg repair time, busiest day",
        "Customer retention analysis &amp; inventory turnover metrics",
        "Service reminders center",
        "Automotive news feed from Google News RSS (cached 15 min)",
        "Project overview PDF generation",
    ]:
        story.append(bullet(b, s))
    story.append(Spacer(1, 6))

    # 2.10 chatbot
    story.append(Paragraph("2.10 chatbot — AI Workshop Assistant (RAG)", s['h2']))
    for b in [
        "<b>Full RAG pipeline:</b> Intent Detection → DB Retrieval → Knowledge Search → LLM → Fallback",
        "<b>13 intents:</b> inventory, repairs, jobcard_summary, maintenance, daily_summary, estimates, customers, mechanics, billing, services, analytics, news, general",
        "KnowledgeDocument model auto-synced via Django signals on every model save/delete",
        "Role-aware responses — mechanics can't see financials",
        "Graceful degradation — falls back to rule-based answers if API fails",
        "Management command: reindex_chatbot_knowledge",
    ]:
        story.append(bullet(b, s))
    story.append(PageBreak())

    # =====================================================================
    # 3. DATA MODEL
    # =====================================================================
    story.append(Paragraph("3. Complete Data Model (16 Models)", s['h1']))
    story.append(hr())

    models_data = [
        ["1",  "User",             "accounts",    "role (admin / manager / receptionist / mechanic / customer)"],
        ["2",  "Customer",         "customers",   "full_name, phone_number, email, portal_user"],
        ["3",  "Vehicle",          "vehicles",    "registration_number, brand, model_name, fuel_type"],
        ["4",  "Service",          "services",    "code, name, standard_price, is_active"],
        ["5",  "Appointment",      "appointments","appointment_number, status, date/time, mechanic"],
        ["6",  "JobCard",          "jobcards",    "job_number, status, complaint, diagnosis, bay_number"],
        ["7",  "JobCardStatusLog", "jobcards",    "old_status → new_status, changed_by"],
        ["8",  "Inspection",       "jobcards",    "13-point checklist, odometer, photo"],
        ["9",  "Estimate",         "billing",     "estimate_number, parts/labor/tax/totals, approval"],
        ["10", "Invoice",          "billing",     "invoice_number, subtotal, tax, total, payment"],
        ["11", "InvoiceLine",      "billing",     "line_type (service/part/manual), qty × price"],
        ["12", "Part",             "inventory",   "part_number, quantity_on_hand, reorder_level"],
        ["13", "StockMovement",    "inventory",   "movement_type (in/out/adj), atomic F() updates"],
        ["14", "ReportSnapshot",   "reports",     "revenue, completed/pending jobs, low_stock"],
        ["15", "ChatHistory",      "chatbot",     "message, response, user"],
        ["16", "KnowledgeDocument","chatbot",     "embeddings, content_hash, source tracking"],
    ]
    story.append(make_table(
        ["#", "Model", "App", "Key Fields"],
        models_data, [22, 100, 72, W - 194], s
    ))
    story.append(Spacer(1, 10))

    # Key relationships
    story.append(Paragraph("Key Relationships", s['h2']))
    rel_data = [
        ["Vehicle",        "FK",       "Customer",  "CASCADE"],
        ["JobCard",        "FK",       "Customer",  "PROTECT"],
        ["JobCard",        "FK",       "Vehicle",   "PROTECT"],
        ["JobCard",        "FK",       "User",      "SET_NULL"],
        ["JobCard",        "M2M",      "Service",   "—"],
        ["Appointment",    "FK",       "Customer",  "PROTECT"],
        ["Appointment",    "FK",       "Vehicle",   "PROTECT"],
        ["Inspection",     "OneToOne", "JobCard",   "CASCADE"],
        ["Invoice",        "OneToOne", "JobCard",   "PROTECT"],
        ["InvoiceLine",    "FK",       "Invoice",   "CASCADE"],
        ["InvoiceLine",    "FK",       "Service / Part", "SET_NULL"],
        ["Estimate",       "FK",       "Customer",  "PROTECT"],
        ["StockMovement",  "FK",       "Part",      "CASCADE"],
        ["ChatHistory",    "FK",       "User",      "CASCADE"],
        ["Customer",       "OneToOne", "User",      "SET_NULL"],
    ]
    story.append(make_table(
        ["Model A", "Relation", "Model B", "on_delete"],
        rel_data, [100, 70, 100, 70], s
    ))
    story.append(PageBreak())

    # =====================================================================
    # 4. URL STRUCTURE
    # =====================================================================
    story.append(Paragraph("4. URL Structure (60+ Endpoints)", s['h1']))
    story.append(hr())

    url_data = [
        ["Auth",            "/accounts/",             "login, signup, logout, dashboard redirect"],
        ["Dashboards",      "/accounts/dashboard/",   "admin/, manager/, receptionist/, mechanic/, customer/"],
        ["Customer Portal", "/accounts/portal/",      "vehicles/, appointments/, jobs/, estimates/, invoices/"],
        ["Customers",       "/customers/",            "CRUD (list, create, edit, delete)"],
        ["Vehicles",        "/vehicles/",             "CRUD + &lt;pk&gt;/history/"],
        ["Services",        "/services/",             "CRUD"],
        ["Appointments",    "/appointments/",         "list, today/, upcoming/, create, edit, cancel, check-in"],
        ["Job Cards",       "/jobcards/",             "list, kanban/, create, edit, delete, inspection, status-update"],
        ["Inventory",       "/inventory/",            "parts CRUD, movements CRUD"],
        ["Billing",         "/billing/",              "invoices (CRUD, print, pay), estimates (CRUD, print, approve, reject, convert)"],
        ["Reports",         "/reports/",              "overview, reminders/, overview-pdf/"],
        ["Chatbot",         "/chatbot/",              "chat page, ask/ (JSON API)"],
        ["Search",          "/accounts/search-api/",  "Global search across all modules"],
    ]
    story.append(make_table(
        ["Module", "Base URL", "Key Endpoints"],
        url_data, [85, 130, W - 215], s
    ))
    story.append(Spacer(1, 10))

    story.append(Paragraph("JSON APIs (3)", s['h2']))
    api_data = [
        ["GET /accounts/search-api/?q=",       "Global search across customers, vehicles, jobs, invoices"],
        ["POST /chatbot/ask/",                 "AI chatbot question/answer (RAG pipeline)"],
        ["POST /jobcards/&lt;pk&gt;/kanban-update/", "Drag-and-drop Kanban status update"],
    ]
    story.append(make_table(
        ["Endpoint", "Purpose"],
        api_data, [200, W - 200], s
    ))
    story.append(PageBreak())

    # =====================================================================
    # 5. AI FEATURES
    # =====================================================================
    story.append(Paragraph("5. The 5 AI Features", s['h1']))
    story.append(hr())

    ai_data = [
        ["RAG Chatbot",           "chatbot/",                  "Intent detection → DB retrieval → knowledge search → LLM → fallback"],
        ["Smart Repair Estimator","jobcards/ai_estimator.py",  "NLP regex parses complaint text → predicts hours, cost, services"],
        ["Note Translator",      "jobcards/ai_translator.py", "Converts mechanic jargon → customer-friendly language"],
        ["Inventory Forecaster",  "inventory/forecasting.py",  "30-day velocity + upcoming demand → stockout prediction"],
        ["Vehicle Health Score",  "vehicles/health_score.py",  "Age + inspections + maintenance → 0–100% score"],
    ]
    story.append(make_table(
        ["Feature", "Location", "How It Works"],
        ai_data, [115, 135, W - 250], s
    ))
    story.append(Spacer(1, 10))

    # RAG details
    story.append(Paragraph("RAG Chatbot — Architecture Detail", s['h2']))
    for b in [
        "<b>Ingestion (Signals):</b> When a record is saved, a signal triggers document embedding. Auto-sync on save/delete/M2M changes.",
        "<b>Intent Detection:</b> 13 intents classify user queries to route retrieval (inventory, repairs, billing, etc.).",
        "<b>Retrieval:</b> Context is dynamically built from database queries based on detected intents.",
        "<b>Generation:</b> Context prepended to system prompt and sent to LLM (OpenRouter/OpenAI).",
        "<b>Fallback:</b> If API fails, rule-based answers are extracted from retrieved context.",
        "<b>Security:</b> Role-aware responses — mechanics cannot see financial data.",
    ]:
        story.append(bullet(b, s))
    story.append(PageBreak())

    # =====================================================================
    # 6. SECURITY MODEL
    # =====================================================================
    story.append(Paragraph("6. Security Model &amp; RBAC", s['h1']))
    story.append(hr())

    story.append(Paragraph("Role-Based Access Control Matrix", s['h2']))

    # RBAC table with checkmarks
    Y = "✓"
    N = "✗"
    L = "Limited"
    rbac_data = [
        ["Customers CRUD",  Y, Y, Y, N, "Own only"],
        ["Vehicles CRUD",   Y, Y, Y, N, "Own only"],
        ["Services Manage",Y, Y, "View", N, N],
        ["Job Cards",       Y, Y, Y, "Assigned", "Own only"],
        ["Inventory",       Y, Y, Y, N, N],
        ["Billing",         Y, Y, Y, N, "Own invoices"],
        ["Reports",         Y, Y, N, N, N],
        ["Chatbot",         Y, Y, Y, "No financials", N],
    ]
    story.append(make_table(
        ["Resource", "Admin", "Manager", "Receptionist", "Mechanic", "Customer"],
        rbac_data, [95, 50, 60, 75, 75, 70], s, first_col_bold=True
    ))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Other Security Measures", s['h2']))
    for b in [
        "CSRF protection on all forms + AJAX requests",
        "Django password validators (similarity, minimum length, common, numeric)",
        "SQL injection protection via Django ORM",
        "XSS protection via template auto-escaping",
        "PROTECT on foreign keys to prevent accidental data deletion",
        "transaction.atomic() for critical multi-step operations",
        ".env file for secrets (excluded from git via .gitignore)",
        "Mechanic isolation — mechanics can only see/edit their assigned job cards",
        "API security: POST-only, JSON validation, method checking, role-based data filtering",
    ]:
        story.append(bullet(b, s))
    story.append(PageBreak())

    # =====================================================================
    # 7. FRONTEND & UX
    # =====================================================================
    story.append(Paragraph("7. Frontend &amp; UX", s['h1']))
    story.append(hr())

    fe_rows = [
        ["Theme",       "Dark glassmorphism with CSS variables, gradients, backdrop-filter"],
        ["Layout",      "Responsive sidebar + top bar with global search"],
        ["Typography",  "Google Fonts — Inter (UI text), Space Grotesk (headings)"],
        ["Charts",      "Chart.js for dashboard visualizations"],
        ["Interactions","Micro-animations, tooltips, toast notifications"],
        ["CSS",         "css/app.css (16.8 KB) — design system, variables, components"],
        ["JavaScript",  "js/app.js (9.5 KB) — Bootstrap init, sidebar, Chart.js"],
    ]
    story.append(make_table(
        ["Aspect", "Detail"],
        fe_rows, [80, W - 80], s
    ))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Reusable Templates", s['h2']))
    tpl_rows = [
        ["module_list.html",           "Generic table/list with search, actions, pagination, print support"],
        ["module_form.html",           "Generic create/edit form layout with cancel button"],
        ["module_confirm_delete.html", "Deletion confirmation dialog"],
        ["module_dashboard.html",      "Dashboard layout"],
    ]
    story.append(make_table(
        ["Template", "Purpose"],
        tpl_rows, [160, W - 160], s
    ))
    story.append(PageBreak())

    # =====================================================================
    # 8. DEVELOPMENT PHASES
    # =====================================================================
    story.append(Paragraph("8. Development Phases", s['h1']))
    story.append(hr())

    phases_data = [
        ["Phase 1", "Foundation",     "Django project, custom User model, RBAC, auth flow"],
        ["Phase 2", "Core Models",    "Customers, Vehicles, Services CRUD"],
        ["Phase 3", "Operations",     "Job Cards, status workflow, audit logs, mechanic isolation"],
        ["Phase 4", "Inventory",      "Parts catalog, stock movements, atomic F() updates, low-stock alerts"],
        ["Phase 5", "Billing",        "Invoices, line items, auto-totals, estimates, approve/reject/convert"],
        ["Phase 6", "Reporting",      "Analytics engine, Chart.js dashboards, news feed, KPI cards"],
        ["Phase 7", "AI Chatbot",     "RAG pipeline, knowledge base, intent detection, signal-based sync"],
        ["Phase 8", "UX Polish",      "Dark glassmorphism theme, responsive layout, micro-animations"],
    ]
    story.append(make_table(
        ["Phase", "Focus", "Key Deliverables"],
        phases_data, [55, 80, W - 135], s
    ))
    story.append(PageBreak())

    # =====================================================================
    # 9. BUSINESS WORKFLOW
    # =====================================================================
    story.append(Paragraph("9. Business Workflow (End-to-End)", s['h1']))
    story.append(hr())

    story.append(Paragraph(
        "The following outlines the complete lifecycle of a vehicle service, "
        "from customer arrival to vehicle delivery:", s['body']
    ))
    story.append(Spacer(1, 6))

    workflow_steps = [
        ("1. Customer Arrives",    "Receptionist creates or looks up customer + vehicle records."),
        ("2. Appointment Booked",  "Scheduled with date, time, reason, and optionally assigned mechanic."),
        ("3. Check-In",            "Appointment status → checked_in; auto-creates a Job Card."),
        ("4. Inspection",          "Mechanic fills the 13-point checklist (engine oil, brakes, tires, battery, etc.)."),
        ("5. Estimate Sent",       "Cost estimate generated (AI-assisted), sent to customer for approval."),
        ("6. Work Begins",         "Job Card status: pending → in_progress (tracked on Kanban board)."),
        ("7. Parts Consumed",      "Stock movements recorded; inventory auto-updated via atomic F() expressions."),
        ("8. Job Completed",       "Status: completed; mechanic notes translated to customer-friendly language."),
        ("9. Invoice Generated",   "Auto-calculated from services + parts used; line items auto-summed."),
        ("10. Payment Recorded",   "Cash / card / bank / mobile banking; partial or full payment supported."),
        ("11. Vehicle Delivered",  "Status: delivered; vehicle health score updated."),
    ]

    wf_table_data = []
    for step, desc in workflow_steps:
        wf_table_data.append([step, desc])
    story.append(make_table(
        ["Step", "Description"],
        wf_table_data, [120, W - 120], s
    ))
    story.append(PageBreak())

    # =====================================================================
    # 10. SUPPORTING TOOLS
    # =====================================================================
    story.append(Paragraph("10. Supporting Tools &amp; Documentation", s['h1']))
    story.append(hr())

    story.append(Paragraph("PDF Generator (create_pdf.py)", s['h2']))
    story.append(Paragraph(
        "A ReportLab-based script that generates <b>Data_Collection_Templates_Stakeholders.pdf</b> — "
        "containing stakeholder data collection templates with CSV import formats for staff accounts, "
        "service catalogs, customer records, vehicle specs, appointments, job cards, inspections, "
        "spare parts inventory, estimates, and invoices. Features professional styling with custom "
        "colors, tables, headers/footers, and page numbers.",
        s['body']
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("Documentation Files", s['h2']))
    doc_rows = [
        ["architecture.md", "System architecture, module descriptions, design patterns, request flow"],
        ["database.md",     "ER diagrams, table descriptions, indexing strategy, data integrity rules"],
        ["phases.md",       "8-phase development timeline with deliverables per phase"],
        ["security.md",     "Security measures, RBAC matrix, production hardening recommendations"],
        ["error_handling.md","Validation, resilience, fallback patterns, test coverage"],
        ["prompts.md",      "AI chatbot system prompt and RAG pipeline documentation"],
    ]
    story.append(make_table(
        ["File", "Purpose"],
        doc_rows, [110, W - 110], s
    ))
    story.append(Spacer(1, 14))

    # Test coverage
    story.append(Paragraph("Test Coverage", s['h2']))
    test_rows = [
        ["accounts",  "Signup flow validation"],
        ["jobcards",  "Vehicle-customer mismatch validation, status log creation"],
        ["inventory", "Stock movement quantity update accuracy"],
        ["billing",   "Recursive invoice line recalculations"],
        ["chatbot",   "Intent detection, retrieval context building"],
        ["reports",   "Report data source validation"],
    ]
    story.append(make_table(
        ["App", "Test Focus"],
        test_rows, [80, W - 80], s
    ))
    story.append(Spacer(1, 14))

    # Final info box
    story.append(info_box(
        "<b>Summary:</b>  This Car Workshop Management System comprises "
        "<b>10 Django apps</b>, <b>16 database models</b>, <b>60+ URL endpoints</b>, "
        "<b>3 JSON APIs</b>, <b>5 user roles</b>, <b>5 AI-powered features</b>, "
        "<b>13 inspection checklist items</b>, <b>4 reusable templates</b>, "
        "and <b>6 test suites</b> — delivering a complete, production-grade "
        "automotive workshop management solution.",
        s, bg=C_TIP_BG, border=C_TIP_BORDER
    ))

    # =====================================================================
    # BUILD
    # =====================================================================
    doc.build(story, canvasmaker=NumberedCanvas)
    return filename


# ─── Main ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    output = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "Project_Overview.pdf")
    build_pdf(output)
    print(f"\n  [OK] PDF generated: {output}\n")
