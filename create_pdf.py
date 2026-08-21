import sys
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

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
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.HexColor("#64748B"))
        
        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(36, 11 * inch - 30, "Car Workshop System — Stakeholder Data Collection Templates")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(36, 11 * inch - 34, 8.5 * inch - 36, 11 * inch - 34)
            
        # Footer
        text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(8.5 * inch - 36, 30, text)
        self.drawString(36, 30, "Confidential & Proprietary — Car Workshop Management System")
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(36, 42, 8.5 * inch - 36, 42)
        
        self.restoreState()

def build_pdf(filename):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=45,
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    # Custom Palette
    c_primary = colors.HexColor("#1E293B")     # Dark Slate
    c_secondary = colors.HexColor("#0284C7")   # Electric Blue
    c_accent = colors.HexColor("#0F766E")      # Teal Accent
    c_bg_light = colors.HexColor("#F8FAFC")    # Slate 50
    c_border = colors.HexColor("#E2E8F0")      # Slate 200
    c_text_dark = colors.HexColor("#0F172A")
    c_code_bg = colors.HexColor("#1E1E2E")     # Dark code block
    c_code_fg = colors.HexColor("#A6ADC8")
    
    # Custom Styles
    style_title = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=c_primary,
        spaceAfter=6
    )
    
    style_subtitle = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=c_secondary,
        spaceAfter=15
    )
    
    style_h1 = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=19,
        textColor=c_primary,
        spaceBefore=16,
        spaceAfter=8,
        keepWithNext=True
    )

    style_h2 = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=c_accent,
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )
    
    style_body = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=c_text_dark,
        spaceAfter=6
    )
    
    style_tbl_header = ParagraphStyle(
        'TblHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.white
    )
    
    style_tbl_cell = ParagraphStyle(
        'TblCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=10.5,
        textColor=c_text_dark
    )
    
    style_tbl_cell_bold = ParagraphStyle(
        'TblCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10.5,
        textColor=c_primary
    )
    
    style_code = ParagraphStyle(
        'CodeStyle',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.5,
        leading=9.5,
        textColor=c_code_fg
    )

    story = []
    
    # --- Title Banner ---
    story.append(Paragraph("Car Workshop Management System", style_title))
    story.append(Paragraph("Comprehensive Stakeholder Data Collection Templates", style_subtitle))
    story.append(HRFlowable(width="100%", thickness=2, color=c_secondary, spaceAfter=12))
    
    intro_text = (
        "This document provides standardized <b>Data Collection Templates</b> for each stakeholder interface "
        "in the Car Workshop Management System. Use these templates to gather, format, and bulk-import operational data "
        "including staff accounts, service catalogs, customer records, vehicle specifications, appointments, job cards, "
        "digital inspections, spare parts inventory, estimates, and invoices."
    )
    story.append(Paragraph(intro_text, style_body))
    story.append(Spacer(1, 10))

    def make_table(headers, data, col_widths):
        table_data = []
        # Header Row
        h_row = [Paragraph(h, style_tbl_header) for h in headers]
        table_data.append(h_row)
        
        for row in data:
            r_row = []
            for idx, cell in enumerate(row):
                if idx == 0:
                    r_row.append(Paragraph(cell, style_tbl_cell_bold))
                else:
                    r_row.append(Paragraph(cell, style_tbl_cell))
            table_data.append(r_row)
            
        t = Table(table_data, colWidths=col_widths)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), c_primary),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('GRID', (0, 0), (-1, -1), 0.5, c_border),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, c_bg_light]),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 4),
        ]))
        return t

    def make_code_box(csv_content):
        lines = csv_content.strip().split('\n')
        formatted_lines = [Paragraph(line.replace(' ', '&nbsp;'), style_code) for line in lines]
        
        t = Table([[formatted_lines]], colWidths=[540])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), c_code_bg),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#313244")),
        ]))
        return t

    # =========================================================================
    # SECTION 1
    # =========================================================================
    story.append(Paragraph("1. Admin & System Manager Interface", style_h1))
    
    # 1.A
    story.append(Paragraph("A. Staff User Account Template", style_h2))
    headers_1a = ["Field Name", "Type", "Req?", "Allowed Values / Format", "Description & Example"]
    data_1a = [
        ["username", "Text", "Yes", "Unique string (lowercase)", "Staff login username (e.g. john_m)"],
        ["email", "Email", "Yes", "Standard email format", "Staff email address (john.m@workshop.com)"],
        ["first_name", "Text", "Yes", "String", "First name of staff member (John)"],
        ["last_name", "Text", "Yes", "String", "Last name of staff member (Miller)"],
        ["role", "Dropdown", "Yes", "admin, manager, receptionist, mechanic", "Assigned access role"],
        ["is_active", "Boolean", "Yes", "TRUE / FALSE", "Account active flag"],
    ]
    story.append(make_table(headers_1a, data_1a, [80, 50, 35, 145, 230]))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>CSV Import Format:</b>", style_body))
    csv_1a = "username,email,first_name,last_name,role,is_active\njohn_m,john.m@workshop.com,John,Miller,mechanic,TRUE\nsarah_r,sarah.r@workshop.com,Sarah,Reed,receptionist,TRUE"
    story.append(make_code_box(csv_1a))
    story.append(Spacer(1, 10))

    # 1.B
    story.append(Paragraph("B. Standard Service Catalog Template", style_h2))
    headers_1b = ["Field Name", "Type", "Req?", "Allowed Values / Format", "Description & Example"]
    data_1b = [
        ["code", "Text", "Yes", "Unique string (SVC-XXX)", "Service reference code (SVC-001)"],
        ["name", "Text", "Yes", "String (max 150 chars)", "Full service name (Full Engine Oil Change)"],
        ["description", "Text", "No", "Free text", "Detailed scope of work"],
        ["standard_price", "Decimal", "Yes", "Number (0.00)", "Base labor/service charge (75.00)"],
        ["is_active", "Boolean", "Yes", "TRUE / FALSE", "Active status in service catalog"],
    ]
    story.append(make_table(headers_1b, data_1b, [80, 50, 35, 145, 230]))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>CSV Import Format:</b>", style_body))
    csv_1b = "code,name,description,standard_price,is_active\nSVC-001,Full Engine Oil Change,Synthetic oil replacement with filter change,75.00,TRUE\nSVC-002,Wheel Alignment & Balancing,4-wheel computerized alignment and balancing,50.00,TRUE\nSVC-003,Brake Pad Replacement,Front/Rear brake pad installation and test,120.00,TRUE"
    story.append(make_code_box(csv_1b))
    story.append(Spacer(1, 15))

    # =========================================================================
    # SECTION 2
    # =========================================================================
    story.append(Paragraph("2. Receptionist / Service Advisor Interface", style_h1))
    
    # 2.A
    story.append(Paragraph("A. Customer Intake Template", style_h2))
    headers_2a = ["Field Name", "Type", "Req?", "Allowed Values / Format", "Description & Example"]
    data_2a = [
        ["full_name", "Text", "Yes", "String (max 255 chars)", "Customer's full name (Robert Fox)"],
        ["phone_number", "Phone", "Yes", "Phone string (max 20)", "Primary phone number (+1-555-0198)"],
        ["email", "Email", "No", "Standard email", "Customer email address"],
        ["address", "Text", "No", "Multiline text", "Street address & location details"],
    ]
    story.append(make_table(headers_2a, data_2a, [80, 50, 35, 145, 230]))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>CSV Import Format:</b>", style_body))
    csv_2a = "full_name,phone_number,email,address\nRobert Fox,+1-555-0198,robert.fox@example.com,742 Evergreen Terrace Springfield\nEmily Watson,+1-555-0144,emily.w@example.com,104 Baker Street London"
    story.append(make_code_box(csv_2a))
    story.append(Spacer(1, 10))

    # 2.B
    story.append(Paragraph("B. Vehicle Master Registration Template", style_h2))
    headers_2b = ["Field Name", "Type", "Req?", "Allowed Values / Format", "Description & Example"]
    data_2b = [
        ["customer_phone", "Phone", "Yes", "Existing Customer Phone", "Link vehicle to customer record"],
        ["registration_number", "Text", "Yes", "Unique License Plate", "Registration number (ABC-1234)"],
        ["brand", "Text", "Yes", "String (Toyota, Honda)", "Vehicle Manufacturer Make"],
        ["model_name", "Text", "Yes", "String (Camry, Civic)", "Specific Vehicle Model"],
        ["manufacture_year", "Integer", "No", "Year YYYY (e.g. 2021)", "Manufacturing Year"],
        ["fuel_type", "Dropdown", "Yes", "petrol, diesel, hybrid, electric, other", "Vehicle fuel category"],
        ["engine_number", "Text", "No", "String", "Engine serial number"],
        ["chassis_number", "Text", "No", "String (VIN)", "Vehicle Identification Number"],
        ["color", "Text", "No", "String", "Exterior vehicle color"],
        ["notes", "Text", "No", "Free text", "Known vehicle conditions/notes"],
    ]
    story.append(make_table(headers_2b, data_2b, [95, 45, 30, 140, 230]))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>CSV Import Format:</b>", style_body))
    csv_2b = "customer_phone,registration_number,brand,model_name,manufacture_year,fuel_type,engine_number,chassis_number,color,notes\n+1-555-0198,ABC-1234,Toyota,Camry,2021,petrol,ENG-998823,VIN1234567890,Black,Minor dent on rear bumper\n+1-555-0144,XYZ-9876,Honda,Civic,2022,hybrid,ENG-776611,VIN0987654321,White,Regular maintenance history"
    story.append(make_code_box(csv_2b))
    story.append(Spacer(1, 10))

    # 2.C
    story.append(Paragraph("C. Appointment Booking Template", style_h2))
    headers_2c = ["Field Name", "Type", "Req?", "Allowed Values / Format", "Description & Example"]
    data_2c = [
        ["customer_phone", "Phone", "Yes", "Phone string", "Target customer phone"],
        ["registration_number", "Text", "Yes", "License plate", "Target vehicle registration"],
        ["appointment_date", "Date", "Yes", "YYYY-MM-DD", "Date of service appointment"],
        ["appointment_time", "Time", "Yes", "HH:MM (24-hour)", "Time slot (10:30)"],
        ["reason", "Text", "Yes", "Multiline text", "Customer reported issue/reason"],
        ["assigned_mechanic", "Text", "No", "Staff username", "Technician assigned"],
        ["status", "Dropdown", "Yes", "scheduled, confirmed, checked_in, completed, cancelled, no_show", "Booking status"],
        ["notes", "Text", "No", "Free text", "Front-desk internal notes"],
    ]
    story.append(make_table(headers_2c, data_2c, [95, 45, 30, 140, 230]))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>CSV Import Format:</b>", style_body))
    csv_2c = "customer_phone,registration_number,appointment_date,appointment_time,reason,assigned_mechanic,status,notes\n+1-555-0198,ABC-1234,2026-08-20,10:30,AC cooling issue and oil replacement,john_m,scheduled,Customer requested morning slot"
    story.append(make_code_box(csv_2c))
    story.append(Spacer(1, 10))

    # 2.D
    story.append(Paragraph("D. Job Card Intake & Repair Order Template", style_h2))
    headers_2d = ["Field Name", "Type", "Req?", "Allowed Values / Format", "Description & Example"]
    data_2d = [
        ["customer_phone", "Phone", "Yes", "Phone string", "Customer contact phone"],
        ["registration_number", "Text", "Yes", "License plate", "Vehicle registration number"],
        ["service_codes", "Text", "No", "Comma-separated codes", "Services requested (SVC-001,SVC-003)"],
        ["assigned_mechanic", "Text", "No", "Staff username", "Mechanic username (john_m)"],
        ["bay_number", "Dropdown", "Yes", "unassigned, bay_1, bay_2, bay_3, lift_a, lift_b, wash_bay", "Allocated service bay"],
        ["complaint", "Text", "Yes", "Multiline text", "Customer reported problem"],
        ["estimated_cost", "Decimal", "No", "Number (0.00)", "Initial cost estimate"],
        ["estimated_delivery", "Date", "No", "YYYY-MM-DD", "Promised delivery date"],
        ["status", "Dropdown", "Yes", "pending, in_progress, waiting_parts, completed, delivered, cancelled", "Job order progress"],
    ]
    story.append(make_table(headers_2d, data_2d, [95, 45, 30, 140, 230]))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>CSV Import Format:</b>", style_body))
    csv_2d = "customer_phone,registration_number,service_codes,assigned_mechanic,bay_number,complaint,estimated_cost,estimated_delivery,status\n+1-555-0198,ABC-1234,\"SVC-001,SVC-003\",john_m,bay_1,Squeaking noise when braking at low speed,195.00,2026-08-15,in_progress"
    story.append(make_code_box(csv_2d))
    story.append(Spacer(1, 15))

    # =========================================================================
    # SECTION 3
    # =========================================================================
    story.append(Paragraph("3. Mechanic / Technician Interface", style_h1))
    
    # 3.A
    story.append(Paragraph("A. Digital Vehicle Inspection Checksheet Template", style_h2))
    headers_3a = ["Field Name", "Type", "Req?", "Allowed Values", "Description"]
    data_3a = [
        ["job_number", "Text", "Yes", "Valid Job Card Number", "Target job card reference (JC-20260814-A1B2C3)"],
        ["odometer", "Integer", "Yes", "Positive Integer", "Current vehicle mileage/odometer reading"],
        ["engine_oil", "Dropdown", "Yes", "good, warning, critical, not_checked", "Engine oil level and cleanliness"],
        ["coolant", "Dropdown", "Yes", "good, warning, critical, not_checked", "Radiator coolant level"],
        ["brake_fluid", "Dropdown", "Yes", "good, warning, critical, not_checked", "Brake fluid level and moisture test"],
        ["battery", "Dropdown", "Yes", "good, warning, critical, not_checked", "Battery voltage and terminal state"],
        ["brakes", "Dropdown", "Yes", "good, warning, critical, not_checked", "Brake pad thickness and rotor condition"],
        ["tires", "Dropdown", "Yes", "good, warning, critical, not_checked", "Tire tread depth and air pressure"],
        ["lights", "Dropdown", "Yes", "good, warning, critical, not_checked", "Headlights, brake lights, indicators"],
        ["suspension", "Dropdown", "Yes", "good, warning, critical, not_checked", "Shock absorbers and suspension bushings"],
        ["steering", "Dropdown", "Yes", "good, warning, critical, not_checked", "Steering rack play and fluid"],
        ["air_filter", "Dropdown", "Yes", "good, warning, critical, not_checked", "Engine air filter element state"],
        ["transmission", "Dropdown", "Yes", "good, warning, critical, not_checked", "Transmission fluid level and shift behavior"],
        ["exterior", "Dropdown", "Yes", "good, warning, critical, not_checked", "Body panel condition, glass, mirrors"],
        ["interior", "Dropdown", "Yes", "good, warning, critical, not_checked", "Dashboard indicators, cabin cleanliness"],
        ["general_summary", "Text", "No", "Free text", "Technician overall assessment summary"],
        ["mechanic_notes", "Text", "No", "Technical text", "Detailed technical repair recommendations"],
    ]
    story.append(make_table(headers_3a, data_3a, [90, 45, 30, 150, 225]))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>CSV Import Format:</b>", style_body))
    csv_3a = "job_number,odometer,engine_oil,coolant,brake_fluid,battery,brakes,tires,lights,suspension,steering,air_filter,transmission,exterior,interior,general_summary,mechanic_notes\nJC-20260814-A1B2C3,45200,good,good,warning,good,critical,good,good,good,good,warning,good,good,good,Front brake pads worn out below safety margin.,Recommend immediate replacement of front brake pads and brake fluid flush."
    story.append(make_code_box(csv_3a))
    story.append(Spacer(1, 10))

    # 3.B
    story.append(Paragraph("B. Mechanic Work Progress & Technical Update Template", style_h2))
    headers_3b = ["Field Name", "Type", "Req?", "Allowed Values / Format", "Description & Example"]
    data_3b = [
        ["job_number", "Text", "Yes", "Valid Job Card Number", "Target Job Card Number"],
        ["diagnosis", "Text", "Yes", "Technical text", "Detailed findings after physical diagnosis"],
        ["work_notes", "Text", "Yes", "Technical text", "Work done, actions taken, parts installed"],
        ["labor_hours", "Decimal", "Yes", "Hours decimal (e.g. 2.50)", "Actual labor time spent"],
        ["status", "Dropdown", "Yes", "in_progress, waiting_parts, completed", "Updated job progress status"],
    ]
    story.append(make_table(headers_3b, data_3b, [80, 50, 35, 145, 230]))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>CSV Import Format:</b>", style_body))
    csv_3b = "job_number,diagnosis,work_notes,labor_hours,status\nJC-20260814-A1B2C3,Front inner brake pads worn to 2mm,Replaced front brake pad set and resurfaced rotors,2.50,completed"
    story.append(make_code_box(csv_3b))
    story.append(Spacer(1, 15))

    # =========================================================================
    # SECTION 4
    # =========================================================================
    story.append(Paragraph("4. Inventory & Spare Parts Manager Interface", style_h1))
    
    # 4.A
    story.append(Paragraph("A. Spare Parts Master Inventory Template", style_h2))
    headers_4a = ["Field Name", "Type", "Req?", "Allowed Values / Format", "Description & Example"]
    data_4a = [
        ["part_number", "Text", "Yes", "Unique Part SKU / Code", "Manufacturer SKU (PRT-OIL-5W30)"],
        ["name", "Text", "Yes", "String (max 150 chars)", "Full part name (Synthetic Engine Oil 5W30)"],
        ["description", "Text", "No", "Free text", "Part specs & vehicle compatibility"],
        ["quantity_on_hand", "Integer", "Yes", "Non-negative Integer", "Current physical stock count in store"],
        ["reorder_level", "Integer", "Yes", "Non-negative Integer", "Minimum threshold to trigger low-stock alert"],
        ["unit_cost", "Decimal", "Yes", "Decimal (0.00)", "Purchase cost price per unit"],
        ["is_active", "Boolean", "Yes", "TRUE / FALSE", "Active part status"],
    ]
    story.append(make_table(headers_4a, data_4a, [95, 45, 30, 140, 230]))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>CSV Import Format:</b>", style_body))
    csv_4a = "part_number,name,description,quantity_on_hand,reorder_level,unit_cost,is_active\nPRT-OIL-5W30,Full Synthetic Engine Oil 5W30 4L,Suitable for modern gasoline engines,45,10,28.50,TRUE\nPRT-BRK-PAD01,Front Brake Pad Set - Toyota Camry,Ceramic low-noise brake pad set,20,5,42.00,TRUE\nPRT-FLT-AIR01,Air Filter Element - Universal,High efficiency air filter,35,8,12.00,TRUE"
    story.append(make_code_box(csv_4a))
    story.append(Spacer(1, 10))

    # 4.B
    story.append(Paragraph("B. Stock Movement & Inventory Log Template", style_h2))
    headers_4b = ["Field Name", "Type", "Req?", "Allowed Values / Format", "Description & Example"]
    data_4b = [
        ["part_number", "Text", "Yes", "Existing part_number", "Target part SKU in inventory"],
        ["movement_type", "Dropdown", "Yes", "in, out, adjustment", "Stock direction (Inward / Outward / Audit)"],
        ["quantity", "Integer", "Yes", "Positive Integer", "Quantity added or deducted"],
        ["reference", "Text", "No", "PO # / Job Card #", "Supplier Invoice or Job Card reference"],
        ["notes", "Text", "No", "Free text", "Movement rationale or supplier details"],
    ]
    story.append(make_table(headers_4b, data_4b, [95, 45, 30, 140, 230]))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>CSV Import Format:</b>", style_body))
    csv_4b = "part_number,movement_type,quantity,reference,notes\nPRT-OIL-5W30,in,50,PO-2026-88,Inward shipment from Apex Auto Suppliers\nPRT-BRK-PAD01,out,1,JC-20260814-A1B2C3,Issued to Mechanic John for Job JC-20260814-A1B2C3"
    story.append(make_code_box(csv_4b))
    story.append(Spacer(1, 15))

    # =========================================================================
    # SECTION 5
    # =========================================================================
    story.append(Paragraph("5. Billing, Cashier & Workshop Manager Interface", style_h1))
    
    # 5.A
    story.append(Paragraph("A. Cost Estimate Template", style_h2))
    headers_5a = ["Field Name", "Type", "Req?", "Allowed Values / Format", "Description & Example"]
    data_5a = [
        ["customer_phone", "Phone", "Yes", "Customer Phone", "Customer phone link"],
        ["registration_number", "Text", "Yes", "License plate", "Vehicle registration"],
        ["job_number", "Text", "No", "Valid job_number", "Associated job card number"],
        ["service_codes", "Text", "No", "Comma-separated codes", "Selected service codes (SVC-001,SVC-003)"],
        ["parts_amount", "Decimal", "Yes", "Decimal (0.00)", "Total cost of estimated spare parts"],
        ["labor_amount", "Decimal", "Yes", "Decimal (0.00)", "Total estimated labor charge"],
        ["discount_amount", "Decimal", "No", "Decimal (0.00)", "Discount applied"],
        ["tax_amount", "Decimal", "No", "Decimal (0.00)", "Estimated tax/VAT"],
        ["validity_date", "Date", "No", "YYYY-MM-DD", "Estimate expiration date"],
        ["status", "Dropdown", "Yes", "draft, sent, pending_approval, approved, rejected, expired, converted", "Approval workflow status"],
        ["notes", "Text", "No", "Free text", "Estimate conditions and notes"],
    ]
    story.append(make_table(headers_5a, data_5a, [95, 45, 30, 140, 230]))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>CSV Import Format:</b>", style_body))
    csv_5a = "customer_phone,registration_number,job_number,service_codes,parts_amount,labor_amount,discount_amount,tax_amount,validity_date,status,notes\n+1-555-0198,ABC-1234,JC-20260814-A1B2C3,\"SVC-001,SVC-003\",85.00,120.00,10.00,9.75,2026-08-30,approved,Estimate includes genuine OEM brake pads"
    story.append(make_code_box(csv_5a))
    story.append(Spacer(1, 10))

    # 5.B
    story.append(Paragraph("B. Invoice & Line Items Settlement Template", style_h2))
    headers_5b = ["Field Name", "Type", "Req?", "Allowed Values / Format", "Description & Example"]
    data_5b = [
        ["job_number", "Text", "Yes", "Valid job_number", "Job Card reference"],
        ["line_type", "Dropdown", "Yes", "service, part, manual", "Type of billed item"],
        ["item_code_or_sku", "Text", "No", "SVC code or Part SKU", "Catalog reference code"],
        ["description", "Text", "Yes", "String (max 255 chars)", "Item description on invoice"],
        ["quantity", "Integer", "Yes", "Positive Integer", "Billed quantity"],
        ["unit_price", "Decimal", "Yes", "Decimal (0.00)", "Unit price per item/hour"],
        ["tax_amount", "Decimal", "No", "Decimal (0.00)", "Total invoice tax"],
        ["amount_paid", "Decimal", "Yes", "Decimal (0.00)", "Payment collected"],
        ["payment_method", "Dropdown", "Yes", "cash, card, bank_transfer, mobile_banking, other", "Payment method"],
        ["payment_reference", "Text", "No", "Transaction ID", "Bank ref or card receipt approval code"],
        ["status", "Dropdown", "Yes", "draft, issued, partially_paid, paid, void", "Invoice settlement status"],
    ]
    story.append(make_table(headers_5b, data_5b, [95, 45, 30, 140, 230]))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>CSV Import Format:</b>", style_body))
    csv_5b = "job_number,line_type,item_code_or_sku,description,quantity,unit_price,tax_amount,amount_paid,payment_method,payment_reference,status\nJC-20260814-A1B2C3,service,SVC-003,Brake Pad Replacement Service,1,120.00,10.00,205.00,card,TXN-99881122,paid\nJC-20260814-A1B2C3,part,PRT-BRK-PAD01,Front Brake Pad Set - Toyota Camry,1,75.00,0.00,0.00,card,TXN-99881122,paid"
    story.append(make_code_box(csv_5b))
    story.append(Spacer(1, 15))

    # =========================================================================
    # SECTION 6
    # =========================================================================
    story.append(Paragraph("6. Customer Portal Interface", style_h1))
    
    story.append(Paragraph("A. Customer Self-Registration & Online Booking Template", style_h2))
    headers_6a = ["Field Name", "Type", "Req?", "Allowed Values / Format", "Description"]
    data_6a = [
        ["full_name", "Text", "Yes", "String", "Customer's full name"],
        ["phone_number", "Phone", "Yes", "Phone format", "Mobile number for SMS/WhatsApp updates"],
        ["email", "Email", "Yes", "Email format", "Customer portal login email address"],
        ["registration_number", "Text", "Yes", "License plate", "Vehicle registration number"],
        ["brand", "Text", "Yes", "String", "Vehicle manufacturer make (e.g. Ford)"],
        ["model_name", "Text", "Yes", "String", "Vehicle model (e.g. Mustang)"],
        ["requested_date", "Date", "Yes", "YYYY-MM-DD", "Desired service appointment date"],
        ["requested_time", "Time", "Yes", "HH:MM", "Preferred time slot (14:00)"],
        ["service_reason", "Text", "Yes", "Free text", "Customer described maintenance/issue details"],
    ]
    story.append(make_table(headers_6a, data_6a, [95, 45, 30, 140, 230]))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>CSV Import Format:</b>", style_body))
    csv_6a = "full_name,phone_number,email,registration_number,brand,model_name,requested_date,requested_time,service_reason\nDavid Clark,+1-555-0777,david.c@example.com,KLL-5544,Ford,Mustang,2026-08-22,14:00,Annual general inspection and synthetic oil change"
    story.append(make_code_box(csv_6a))
    story.append(Spacer(1, 15))

    # =========================================================================
    # SECTION 7
    # =========================================================================
    story.append(Paragraph("7. Data Entry Workflow & Sequence", style_h1))
    workflow_text = (
        "To ensure database integrity and foreign key relationship compliance, follow this exact data population sequence:<br/><br/>"
        "<b>1. Master Configuration & Catalog Setup:</b> Populate <i>Staff User Accounts</i>, <i>Standard Service Catalog</i>, and <i>Spare Parts Master Inventory</i>.<br/>"
        "<b>2. Customer & Vehicle Onboarding:</b> Register <i>Customers</i> first, then link their respective <i>Vehicles</i>.<br/>"
        "<b>3. Operational Scheduling & Reception:</b> Create <i>Appointments</i> and open active <i>Job Cards</i>.<br/>"
        "<b>4. Workshop Execution:</b> Perform <i>Digital Vehicle Inspections</i>, log <i>Technical Diagnosis</i>, and record <i>Stock Movements</i> for used spare parts.<br/>"
        "<b>5. Financial Settlement:</b> Generate <i>Cost Estimates</i>, issue final <i>Invoices & Line Items</i>, and record payment receipts."
    )
    story.append(Paragraph(workflow_text, style_body))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF generated successfully at: {filename}")

if __name__ == "__main__":
    out_path = "c:\\2nd_updated_test_version\\Car_Workshop_System\\Data_Collection_Templates_Stakeholders.pdf"
    build_pdf(out_path)
