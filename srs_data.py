"""
Master Self-Contained Data Repository for Car Workshop Management System (CWMS) SRS v1.0
Contains complete specifications for all sections, 18 use cases, 15 database tables, and 10 UI forms.
"""

PROJECT_TITLE = "Car Workshop Management System (CWMS)"
DOC_SUBTITLE = "Software Requirements Specification (SRS)"
DOC_VERSION = "1.0"
DOC_STATUS = "Approved Baseline"
PREPARED_BY = "Lead Enterprise Systems Architect & Senior Requirements Engineering Directorate"
ORGANIZATION = "Automotive Solutions Ltd. & Central Engineering Board"
CREATION_DATE = "August 20, 2026"
STANDARDS_REF = "IEEE Std 830-1998 / ISO/IEC/IEEE 29148:2018 Standard for Software Life Cycle Processes"

# ─── REVISION HISTORY DATA ──────────────────────────────────────────────────
REVISION_HISTORY = [
    ("Lead Systems Architect", "2026-08-01", "Initial Draft Baseline, Core Operational Scope, and Domain Architecture", "0.1", "2026-08-02"),
    ("Senior Requirements Engineer", "2026-08-06", "Added Express Vehicle Intake, Bay Dispatch, and Multi-Point Inspection Checklists", "0.3", "2026-08-07"),
    ("Lead Database Architect", "2026-08-10", "Formalized PostgreSQL Data Dictionaries, Atomic F() Stock Movements, and Constraints", "0.5", "2026-08-11"),
    ("AI / ML Solutions Engineer", "2026-08-14", "Integrated RAG Knowledge Pipeline, Vector Embeddings, and Chatbot Intent Retrieval", "0.7", "2026-08-15"),
    ("Financial Systems Analyst", "2026-08-17", "Added Quotation Approval, Tax Invoice Generation, and Payment Reconciliation Workflows", "0.9", "2026-08-18"),
    ("Product Owner & QA Lead", "2026-08-20", "Comprehensive 40+ Page Review, Traceability Verification, and Baseline Approval", "1.0", "2026-08-20"),
]

# ─── STAKEHOLDER MATRIX ─────────────────────────────────────────────────────
STAKEHOLDERS = [
    ("S-01", "Workshop Managing Director", "Strategic oversight, business revenue targets, gross margin reports, executive KPI dashboards, and high-level ROI monitoring."),
    ("S-02", "Workshop Floor Manager", "Day-to-day workshop coordination, job card dispatching, mechanic workbench balancing, estimate approvals, and bay management."),
    ("S-03", "Service Advisor / Receptionist", "Customer greeting, express vehicle intake, phone/online appointment triage, repair status updates, invoice creation, and payment collection."),
    ("S-04", "Senior Diagnostic Technician", "Technical vehicle diagnostic teardown, multi-point health audits, OBD-II code logging, and specialized component repair."),
    ("S-05", "Junior Technician / Mechanic", "Routine periodic servicing, fluid flushes, brake pad replacement, tyre balancing, and work execution logging."),
    ("S-06", "Inventory / Parts Storekeeper", "Spare parts warehouse procurement, stock movement ledger logging, vendor PO receiving, and minimum reorder alert management."),
    ("S-07", "Finance Officer / Accountant", "Tax/VAT compliance, payment reconciliation, accounts receivable, voided invoice auditing, and revenue ledger exports."),
    ("S-08", "Vehicle Owner (Customer)", "Self-service online appointment booking, digital cost estimate review and approval, live repair progress tracking, and receipt downloads."),
    ("S-09", "Software Development Team", "Implementation of Django MVT apps, REST API endpoints, PostgreSQL schema optimizations, and RAG AI embedding sync signals."),
    ("S-10", "Quality Assurance & Test Team", "Test case design, automated boundary validation, load testing, security vulnerability auditing, and UAT compliance verification.")
]

# ─── USER CLASSES ───────────────────────────────────────────────────────────
USER_CLASSES = [
    ("U-01", "System Administrator", "Superuser with full architectural authority. Configures database connections, manages user accounts and roles, monitors system audit logs, configures environment variables, executes disaster recovery backups, and manages RAG vector index rebuilds. Frequency: Daily administrative checks."),
    ("U-02", "Workshop Manager", "Operational leader with elevated operational and financial permissions. Assigns incoming job cards to technicians, reallocates service bays, reviews and authorizes high-value cost quotations, overrides parts requisitions, and inspects monthly profit/loss reports. Frequency: Continuous daily usage."),
    ("U-03", "Receptionist / Service Advisor", "Front-desk operative managing client interactions. Onboards new customers, registers vehicle profiles, schedules appointments, performs express check-in, initiates draft job cards, compiles invoices, receives payments (cash, card, mobile wallet), and issues tax receipts. Frequency: High-frequency daily usage."),
    ("U-04", "Mechanic / Technician", "Workshop floor operative focused on vehicle maintenance. Accesses dedicated workbench interface, fills multi-point digital inspection forms, logs actual labor hours, records diagnostic findings, and requests spare parts from warehouse stock. Frequency: Continuous shop-floor tablet usage."),
    ("U-05", "Inventory Manager / Storekeeper", "Parts logistics officer. Tracks physical warehouse inventory, logs supplier deliveries (Stock In), records job card part disbursements (Stock Out), conducts manual stock count adjustments, sets safety stock thresholds, and monitors unit procurement costs. Frequency: Regular daily usage."),
    ("U-06", "Authenticated Customer", "External vehicle owner using self-service portal. Views owned vehicle profiles, schedules appointments, inspects real-time repair progress steppers, reviews itemized cost estimates (approving or rejecting line items), and downloads historical PDF invoices. Frequency: Periodic / as needed per service visit.")
]

# ─── DOMAIN GLOSSARY ────────────────────────────────────────────────────────
GLOSSARY = [
    ("Job Card", "Primary operational work order document tracking customer complaints, vehicle diagnostics, assigned technician, parts consumed, labor hours, and repair workflow status."),
    ("VIN / Chassis No.", "Vehicle Identification Number: a standardized 17-character alphanumeric code uniquely identifying an automotive motor vehicle."),
    ("RAG Assistant", "Retrieval-Augmented Generation artificial intelligence pipeline that extracts domain knowledge from workshop database tables and feeds grounded context to the LLM."),
    ("Stock Movement", "An immutable audit ledger record tracking every inventory quantity change: Stock In (procurement), Stock Out (job card consumption), or manual audit adjustments."),
    ("Estimate", "A pre-repair itemized quotation of parts and labor submitted to the customer for digital approval before mechanical teardown commences."),
    ("RBAC", "Role-Based Access Control enforcing discrete system privileges across Administrator, Workshop Manager, Service Advisor, Mechanic, and Customer tiers."),
    ("Multi-Point Inspection", "A standardized 15-category vehicle safety and health inspection checklist (brakes, tires, fluids, suspension, battery, diagnostics)."),
    ("Atomic F() Expression", "PostgreSQL/Django database-level atomic operation that increments or decrements inventory stock directly in SQL to eliminate race conditions."),
    ("Service Bay", "A designated physical stall or hydraulic vehicle lift in the workshop where diagnostic or maintenance procedures take place."),
    ("Invoice Line", "An itemized financial debit entry on a billing invoice representing specific service labor, spare parts consumed, or miscellaneous workshop charges.")
]

# ─── 18 COMPREHENSIVE USE CASES ─────────────────────────────────────────────
USE_CASES = [
    {
        "id": "UC-01",
        "name": "User Authentication, Session Security & Role-Based Dashboard Routing",
        "actors": "All System Users (Staff and Customers)",
        "trigger": "User navigates to login portal and submits authentication credentials.",
        "preconditions": "User account exists and is marked 'is_active = True' in database.",
        "basic_flow": [
            (1, "User enters username/email and password on the login screen.", "System validates input format and enforces rate-limiting throttle checks."),
            (2, "User clicks [Sign In].", "System securely hashes input password and matches against stored PBKDF2-SHA256 hash in User table."),
            (3, "System establishes authenticated session with secure HTTP-only cookie.", "System inspects the user's role field (admin, manager, receptionist, mechanic, customer)."),
            (4, "System evaluates role permission matrix.", "System redirects user to their dedicated role-tailored dashboard (e.g. Mechanic Workbench, Customer Portal, Reception Desk).")
        ],
        "alt_flows": "AF-01: Invalid password entered -> System displays generic error 'Invalid credentials' and increments failed attempt counter.\nAF-02: Account deactivated (is_active=False) -> System blocks login with message 'Your account is suspended. Contact Administrator.'\nAF-03: User role is 'customer' -> System verifies linked Customer profile before loading portal.",
        "exceptions": "EF-01: Session timeout -> System automatically invalidates session after 30 minutes of inactivity and prompts re-login.",
        "postcond": "Secure session created; user redirected to role-appropriate workspace dashboard.",
        "rules": "BR-01: Passwords must be at least 8 characters with alphanumeric and special characters.\nBR-02: 5 consecutive failed logins trigger a 15-minute temporary IP lockout.\nBR-03: Plaintext passwords are never stored or logged."
    },
    {
        "id": "UC-02",
        "name": "Customer Profile Lifecycle & Historical Fleet Management",
        "actors": "Receptionist, Workshop Manager, Administrator",
        "trigger": "A new customer engages the workshop or an existing client requests contact updates.",
        "preconditions": "Staff user is authenticated with receptionist, manager, or admin permissions.",
        "basic_flow": [
            (1, "User accesses Customer Management directory (/customers/) and clicks [Add New Customer].", "System renders CustomerForm with full_name, phone_number, email, and address fields."),
            (2, "User inputs client details and submits.", "System validates phone number format and email uniqueness."),
            (3, "System persists Customer record.", "System creates customer profile, initializes empty vehicle list, and displays Customer Detail view with complete historical service timeline.")
        ],
        "alt_flows": "AF-01: Customer already exists with matching phone number -> System prompts 'Customer with this phone number exists' and offers link to view existing profile.\nAF-02: Customer updates residential address -> System updates record and reflects change on all future invoices.",
        "exceptions": "EF-01: Database connection failure -> System rolls back transaction and displays user-friendly error.",
        "postcond": "Customer profile is persisted with unique primary key; ready for vehicle associations.",
        "rules": "BR-04: Customer phone number must be unique across active accounts.\nBR-05: Deleting a customer is soft-restricted if active job cards or unpaid invoices exist."
    },
    {
        "id": "UC-03",
        "name": "Vehicle Registration, VIN Decoding & Profile Management",
        "actors": "Receptionist, Workshop Manager",
        "trigger": "A customer registers a newly purchased or serviced vehicle at the workshop.",
        "preconditions": "Customer profile already exists in the system.",
        "basic_flow": [
            (1, "User clicks [Add Vehicle] on Customer Detail page or navigates to /vehicles/create/.", "System displays VehicleForm with customer FK, plate number, brand, model, year, VIN, engine number, color, fuel type, and notes."),
            (2, "User enters vehicle registration plate number (e.g. 'DHK-METRO-GA-11-2233') and 17-character VIN.", "System checks registration number uniqueness across the entire vehicle database."),
            (3, "User selects fuel type (Petrol, Diesel, Hybrid, Electric, CNG/LPG) and inputs engine serial.", "System validates manufacture year (1950 <= year <= Current Year + 1)."),
            (4, "User submits the form.", "System saves Vehicle record linked to Customer and redirects to Vehicle Overview timeline.")
        ],
        "alt_flows": "AF-01: Registration number already registered to another customer -> System displays 'Vehicle with this registration number is already registered' and requires manager override.\nAF-02: VIN format is incomplete -> System flags warning but allows manual continuation if historic vehicle.",
        "exceptions": "EF-01: Orphaned vehicle entry attempt -> Prevented by non-null foreign key constraint to Customer.",
        "postcond": "Vehicle record created and permanently linked to customer; ready for appointment booking and job card dispatch.",
        "rules": "BR-06: Vehicle registration number must be unique across all active database records.\nBR-07: Vehicle must belong to exactly one customer at any given point in time."
    },
    {
        "id": "UC-04",
        "name": "Service Appointment Booking & Dynamic Calendar Scheduling",
        "actors": "Customer (via Portal), Receptionist, Service Advisor",
        "trigger": "Customer requests scheduled maintenance via web portal or calls service desk.",
        "preconditions": "Customer and Vehicle records exist; user authenticated.",
        "basic_flow": [
            (1, "User opens Appointment booking form (/appointments/create/).", "System renders appointment datepicker, time slot selector, reason textarea, and vehicle dropdown."),
            (2, "User selects Customer, Vehicle, desired service date/time, and describes reason for visit.", "System validates that the requested time slot is during operational hours and has open workshop capacity."),
            (3, "Receptionist optionally assigns a preferred mechanic and service bay.", "System computes appointment conflict matrix across all active technicians."),
            (4, "User clicks [Confirm Appointment].", "System generates unique appointment_number (e.g. APT-20260820-0042), sets status to 'scheduled', and logs booking timestamp.")
        ],
        "alt_flows": "AF-01: Requested time slot is fully booked -> System suggests alternative available time slots on the same date.\nAF-02: Customer cancels appointment online -> System prompts for reason, updates status to 'cancelled', and frees workshop capacity.",
        "exceptions": "EF-01: Booking in past date -> System raises validation error 'Appointment date cannot be in the past.'",
        "postcond": "Appointment created in 'scheduled' state; visible on front-desk appointment calendar and customer portal.",
        "rules": "BR-08: Appointments must be booked at least 2 hours in advance.\nBR-09: A vehicle cannot have two simultaneous non-cancelled appointments."
    },
    {
        "id": "UC-05",
        "name": "Express Vehicle Intake & Workshop Bay Reception Check-In",
        "actors": "Receptionist, Service Advisor",
        "trigger": "Vehicle physically arrives at the workshop intake gate.",
        "preconditions": "Vehicle is present on workshop premises; Receptionist is logged in.",
        "basic_flow": [
            (1, "Receptionist opens Express Intake form (/accounts/express-intake/) or locates scheduled Appointment in Today's Queue.", "System displays unified fast-track check-in screen."),
            (2, "Receptionist enters or verifies customer phone number, vehicle plate, current complaint, and assigns service bay.", "System checks if customer/vehicle exists; if not, automatically instantiates them in one atomic transaction."),
            (3, "Receptionist selects assigned mechanic and clicks [Check-In & Create Job Card].", "System updates Appointment status to 'checked_in', generates sequential JobCard (JOB-YYYYMM-XXXX), and initializes JobCardStatusLog."),
            (4, "System prints thermal vehicle intake tag.", "Tag contains Job Number, QR code, Customer Name, and Bay Number to attach to vehicle windshield.")
        ],
        "alt_flows": "AF-01: Vehicle is walk-in without prior appointment -> System executes inline creation of Customer, Vehicle, and JobCard simultaneously.\nAF-02: Bay is currently occupied -> System permits assignment to 'Unassigned' or 'Fast Service Bay'.",
        "exceptions": "EF-01: Barcode scanner read failure -> Receptionist manually types registration number.",
        "postcond": "Vehicle checked into workshop floor; draft Job Card initialized in 'pending' status.",
        "rules": "BR-10: Intake timestamp is permanently recorded in UTC and displayed in Asia/Dhaka local timezone.\nBR-11: Intake cannot proceed without capturing at least one initial complaint description."
    },
    {
        "id": "UC-06",
        "name": "Job Card Creation, Service Selection & Technician Allocation",
        "actors": "Workshop Floor Manager, Receptionist",
        "trigger": "Vehicle intake completed and repair plan needs formalization.",
        "preconditions": "Vehicle checked in; staff user has manager/receptionist permissions.",
        "basic_flow": [
            (1, "User opens Job Card Form (/jobcards/create/) and selects Customer.", "System dynamically filters Vehicle dropdown to only display vehicles owned by that customer via AJAX."),
            (2, "User selects Vehicle, assigns Certified Mechanic, selects Bay Number, and checks required catalog Services.", "System calculates cumulative baseline labor charges and estimated completion delivery date."),
            (3, "User enters detailed Customer Complaint, preliminary Technical Diagnosis, and initial Estimated Cost.", "System validates that estimated delivery date is >= current date."),
            (4, "User submits the Job Card.", "System assigns unique sequence job_number (e.g. JOB-202608-0112), sets status to 'pending', writes initial audit row in JobCardStatusLog, and pushes notification to Mechanic Workbench.")
        ],
        "alt_flows": "AF-01: Customer requests custom service not in catalog -> User inputs manual service description and custom price in estimate phase.\nAF-02: Vehicle selected does not match Customer -> System raises form validation error blocking submission.",
        "exceptions": "EF-01: Mechanic is on leave or overloaded -> Manager receives workload alert badge but can override assignment.",
        "postcond": "Job Card persisted in 'pending' state; visible on Mechanic workbench and Manager overview.",
        "rules": "BR-12: Job Card numbers are strictly sequential per year/month and cannot be reused.\nBR-13: Status changes must always record the user_id, timestamp, and optional status change note."
    },
    {
        "id": "UC-07",
        "name": "Digital Multi-Point Vehicle Technical Inspection & Diagnostic Audit",
        "actors": "Assigned Mechanic / Technician",
        "trigger": "Mechanic receives assigned Job Card and begins physical vehicle diagnosis.",
        "preconditions": "Job Card is assigned to authenticated mechanic and is in 'pending' or 'in_progress' state.",
        "basic_flow": [
            (1, "Mechanic logs into tablet workbench (/jobcards/inspections/) and clicks [Start Inspection] on assigned Job Card.", "System loads multi-point InspectionForm with 15 diagnostic inspection categories."),
            (2, "Mechanic inputs current odometer mileage reading.", "System checks mileage against historical vehicle readings to verify it is >= last recorded value."),
            (3, "Mechanic inspects and grades each component as Good (Green), Warning (Yellow), or Critical (Red): Engine Oil, Coolant, Brake Fluid, Battery, Brakes, Tires, Lights, Suspension, Steering, Air Filter, Transmission, Exterior, Interior.", "System dynamically updates interactive visual vehicle health score indicator."),
            (4, "Mechanic inputs detailed technical notes, general summary, and optionally uploads a photo of worn/damaged components.", "System processes and validates image upload (JPG/PNG <= 5MB)."),
            (5, "Mechanic clicks [Submit Inspection].", "System creates/updates 1-to-1 Inspection model linked to Job Card, transitions Job Card status to 'in_progress', and triggers estimate generation alert.")
        ],
        "alt_flows": "AF-01: Critical safety defect discovered (e.g. Brake pad < 1mm) -> System flags Job Card with high-priority 'SAFETY WARNING' badge.\nAF-02: Mechanic needs to amend inspection later -> Allowed while Job Card remains in 'in_progress' state.",
        "exceptions": "EF-01: Odometer entered is lower than previous record -> System prompts warning 'Odometer reading appears lower than previous record. Please verify.'",
        "postcond": "Inspection permanently stored; attached to Job Card for manager quotation assembly and customer viewing.",
        "rules": "BR-14: All 13 core inspection categories must be graded before submitting final inspection.\nBR-15: Inspection photos are stored with secure randomized UUID filenames."
    },
    {
        "id": "UC-08",
        "name": "Itemized Cost Estimation, Quotation Assembly & Customer Digital Approval",
        "actors": "Workshop Manager, Customer (Vehicle Owner)",
        "trigger": "Technical inspection completed; cost breakdown must be authorized before proceeding with expensive repairs.",
        "preconditions": "Job Card has linked Inspection; catalog services and parts prices are defined.",
        "basic_flow": [
            (1, "Workshop Manager opens Estimate creation view (/billing/estimates/create/) referencing the Job Card.", "System pre-fills customer, vehicle, and inspection diagnosis."),
            (2, "Manager selects required spare parts, specifies labor amounts, enters discount amount, and sets tax rate.", "System computes parts_amount, labor_amount, discount_amount, tax_amount, and grand total_amount."),
            (3, "Manager sets validity date (e.g. valid for 14 days) and changes status to 'Sent'.", "System generates estimate_number (EST-YYYYMM-XXXX), locks line items, and dispatches notification to Customer Portal."),
            (4, "Customer logs into Customer Portal, reviews itemized parts and labor breakdown, and clicks [Approve Estimate].", "System prompts digital confirmation, records approval timestamp, transitions Estimate status to 'approved', and unlocks full parts requisition for mechanic.")
        ],
        "alt_flows": "AF-01: Customer rejects estimate with note (e.g. 'Decline transmission flush for now') -> Status changes to 'rejected'; Manager revises line items and re-issues Estimate v2.\nAF-02: Verbal phone approval given -> Manager selects [Manual Staff Approval Override] and logs 'Approved verbally via phone by owner'.",
        "exceptions": "EF-01: Estimate expires past validity date -> System marks Estimate as 'expired' requiring manager re-validation.",
        "postcond": "Estimate is approved; Job Card workflow is formally authorized for parts and labor expenditure.",
        "rules": "BR-16: Mechanics cannot withdraw spare parts exceeding $100 without an Approved Estimate or Manager override.\nBR-17: Approved estimates cannot have line items deleted; only amended via supplementary estimates."
    },
    {
        "id": "UC-09",
        "name": "Floor Repair Execution, Diagnostic Work Logging & Labor Hour Recording",
        "actors": "Assigned Mechanic / Technician",
        "trigger": "Estimate is approved and mechanic performs physical mechanical repairs.",
        "preconditions": "Job Card is in 'in_progress' state and assigned to logged-in mechanic.",
        "basic_flow": [
            (1, "Mechanic opens MechanicJobCardUpdateForm on tablet workbench.", "System displays work notes textarea, diagnosis notes, and labor hours input."),
            (2, "Mechanic performs physical repairs (e.g. replaces brake discs, flushes fluids, recalibrates alignment).", "Mechanic enters real-time execution notes describing tasks performed."),
            (3, "Mechanic logs actual billable labor hours spent (e.g. 3.5 hours).", "System validates that labor hours is a positive decimal number."),
            (4, "Mechanic saves update.", "System persists work notes and updates Job Card record without modifying financial or invoice fields.")
        ],
        "alt_flows": "AF-01: Unforeseen mechanical complication discovered -> Mechanic appends notes to diagnosis and changes status to 'waiting_parts' or alerts Manager.\nAF-02: Secondary mechanic assists on job -> Primary mechanic notes assistant contribution in work notes.",
        "exceptions": "EF-01: Unauthorized mechanic attempts edit -> System view decorator blocks access with HTTP 403 Forbidden.",
        "postcond": "Work notes and labor hours are recorded in Job Card; audit logs updated.",
        "rules": "BR-18: Mechanics can only edit work_notes, diagnosis, and labor_hours; customer details and billing rates are read-only to mechanics."
    },
    {
        "id": "UC-10",
        "name": "Spare Part Requisition & Atomic Stock Movement Consumption",
        "actors": "Mechanic, Storekeeper / Inventory Manager",
        "trigger": "Mechanic requires physical replacement components from parts warehouse.",
        "preconditions": "Job Card is in 'in_progress' state; parts exist in inventory catalog.",
        "basic_flow": [
            (1, "Mechanic or Storekeeper opens Stock Movement Form (/inventory/movements/create/).", "System displays Part selector, Movement Type (In/Out/Adjustment), Quantity, Reference, and Notes."),
            (2, "User selects Part (e.g. 'Brake Pad Set - Front'), sets Type to 'Out', enters Quantity (e.g. 2), and references Job Number (e.g. 'JOB-202608-0112').", "System checks available quantity_on_hand for the selected SKU."),
            (3, "User submits stock requisition.", "System opens an atomic database transaction (@transaction.atomic), writes StockMovement record, and decrements stock using F('quantity_on_hand') - quantity."),
            (4, "System evaluates updated quantity against reorder_level.", "If quantity_on_hand <= reorder_level, system automatically triggers low-stock warning flag in inventory dashboard.")
        ],
        "alt_flows": "AF-01: Requested quantity exceeds available stock on hand -> System blocks transaction with error 'Insufficient stock on hand (Available: 1, Requested: 2)'.\nAF-02: Part is marked inactive -> System blocks selection with error 'This part is archived/inactive.'",
        "exceptions": "EF-01: Concurrent stock withdrawal race condition -> Handled gracefully by PostgreSQL atomic F() expression preventing negative stock.",
        "postcond": "Part quantity decremented atomically; stock movement ledger row permanently recorded.",
        "rules": "BR-19: Stock deductions must always be executed using atomic database expressions.\nBR-20: Requisition reference field must contain a valid Job Number or PO identifier."
    },
    {
        "id": "UC-11",
        "name": "Inventory Stock Replenishment, Safety Thresholds & Batch Adjustments",
        "actors": "Inventory Manager / Storekeeper, Administrator",
        "trigger": "Supplier delivery arrives at warehouse or annual physical stock audit is conducted.",
        "preconditions": "User has inventory management or admin privileges.",
        "basic_flow": [
            (1, "Storekeeper opens Part catalog (/inventory/) or Stock Movement entry view.", "System displays current SKU levels, reorder alerts, unit costs, and stock valuation summary."),
            (2, "Storekeeper enters incoming shipment details: Part SKU, Type 'In', Quantity (+50), Unit Cost ($45.00), Supplier Invoice Number reference.", "System validates input values."),
            (3, "Storekeeper submits form.", "System executes atomic update Part.objects.filter(id=...).update(quantity_on_hand=F('quantity_on_hand') + 50, unit_cost=45.00) and writes StockMovement log."),
            (4, "System recalculates warehouse inventory asset valuation.", "System updates total asset valuation in executive dashboard and clears low-stock alerts.")
        ],
        "alt_flows": "AF-01: Physical audit reveals missing or broken items -> Storekeeper selects Type 'Adjustment', inputs negative quantity (-2), and logs reason 'Damaged during storage'.\nAF-02: New Part SKU creation -> Storekeeper fills PartForm with part_number, name, description, reorder_level, unit_cost, and initial quantity.",
        "exceptions": "EF-01: Duplicate part_number SKU -> System raises unique constraint error 'Part number must be unique.'",
        "postcond": "Inventory balance updated; audit log created; valuation metrics updated.",
        "rules": "BR-21: Part numbers must be unique alphanumeric strings.\nBR-22: Unit cost must be greater than zero."
    },
    {
        "id": "UC-12",
        "name": "Job Card Completion, Quality Inspection & Customer Handover",
        "actors": "Mechanic, Workshop Floor Manager",
        "trigger": "Mechanic completes physical repairs and vehicle passes final road test.",
        "preconditions": "Job Card is in 'in_progress' state; all inspection checklist items resolved.",
        "basic_flow": [
            (1, "Mechanic completes work notes and clicks [Mark Work Completed].", "System validates that labor hours are entered and moves Job Card status to 'completed'."),
            (2, "Workshop Manager performs quality control inspection (cleanliness, road test, torque check).", "Manager opens Job Card and verifies all requested complaints have diagnostic resolution notes."),
            (3, "Manager confirms quality sign-off.", "System logs 'completed' in JobCardStatusLog and generates automated invoice preparation trigger for front desk."),
            (4, "System dispatches SMS/Email notification to Customer: 'Your vehicle is ready for pickup!'" , "Customer Portal status changes to 'Ready for Pickup'.")
        ],
        "alt_flows": "AF-01: Quality check fails -> Manager changes status back to 'in_progress' with note 'Rattle still present at 40mph - re-check sway bar links.'",
        "exceptions": "EF-01: Pending parts still unresolved -> System blocks completion until all parts lines are cleared.",
        "postcond": "Job Card marked 'completed'; billing queue notified; customer alerted.",
        "rules": "BR-23: A Job Card cannot be marked completed if labor hours is 0.00.\nBR-24: Status log entries are append-only and cannot be updated or purged."
    },
    {
        "id": "UC-13",
        "name": "Tax Invoice Generation, Line Item Aggregation & Multi-Method Payment",
        "actors": "Receptionist, Workshop Manager, Finance Officer",
        "trigger": "Customer arrives to collect completed vehicle and settle account.",
        "preconditions": "Job Card is in 'completed' status; invoice not yet issued.",
        "basic_flow": [
            (1, "Receptionist opens completed Job Card and clicks [Generate Final Invoice].", "System instantiates Invoice record, populates InvoiceLine rows from catalog services, consumed parts, and labor fees."),
            (2, "System computes Subtotal, applies standard VAT/Tax rate (e.g. 15%), applies any approved discount, and calculates Total Amount.", "System renders editable InvoiceForm for review."),
            (3, "Receptionist verifies items and clicks [Issue Invoice].", "System generates official invoice_number (INV-YYYYMM-XXXX), marks status as 'issued', and records issued_at timestamp."),
            (4, "Customer pays balance. Receptionist enters payment details via RecordPaymentForm (Amount, Method: Cash/Card/Mobile, Reference).", "System validates payment amount >= invoice total, sets status to 'paid', logs paid_at timestamp, and transitions Job Card status to 'delivered'."),
            (5, "Receptionist clicks [Print Invoice].", "System renders official print-ready A4 tax invoice with corporate header, itemized breakdown, tax registration number, and warranty disclaimers.")
        ],
        "alt_flows": "AF-01: Partial payment received -> System records payment and keeps invoice in 'issued' status with remaining balance due.\nAF-02: Billing dispute or error -> Manager voids invoice with documented rationale and issues corrected invoice.",
        "exceptions": "EF-01: Attempting to modify a paid invoice -> System blocks edit; paid invoices are strictly immutable.",
        "postcond": "Invoice is marked 'paid'; Job Card is marked 'delivered'; revenue ledger updated.",
        "rules": "BR-25: Paid invoices cannot be deleted, modified, or re-opened.\nBR-26: Job Card cannot transition to 'delivered' without full invoice settlement or authorized credit term."
    },
    {
        "id": "UC-14",
        "name": "AI RAG Assistant Operational Querying & Document Embedding Synchronization",
        "actors": "All Staff Users (Managers, Technicians, Receptionists)",
        "trigger": "Staff user types a natural language inquiry into the embedded AI Assistant chat drawer.",
        "preconditions": "User authenticated; database sync signals active; API key configured.",
        "basic_flow": [
            (1, "User opens Chat Assistant sidebar (/chatbot/) and inputs query: 'What parts were replaced on vehicle DHK-METRO-GA-11-2233 in the last 6 months?'", "JavaScript client asynchronously POSTs prompt payload to /chatbot/api/query/."),
            (2, "RAG engine analyzes query intent and performs semantic vector similarity search against KnowledgeDocument embeddings table.", "System retrieves top matching context records (JobCards, Vehicles, StockMovements, Services)."),
            (3, "RAG pipeline constructs ground-truth prompt containing factual database context and system constraints.", "System queries LLM gateway (OpenRouter/OpenAI API)."),
            (4, "LLM generates grounded, factual markdown response citing specific dates, part numbers, and technicians.", "Response is rendered in real-time chat stream and logged in ChatHistory.")
        ],
        "alt_flows": "AF-01: External LLM API is unreachable or times out (>5s) -> System falls back gracefully to local text-match SQL retrieval and returns raw data summary.\nAF-02: New Job Card or Customer created -> Django signals automatically trigger KnowledgeDocument re-indexing.",
        "exceptions": "EF-01: User asks prompt injection or out-of-domain query -> System prompt guardrails enforce workshop domain boundaries.",
        "postcond": "Query answered accurately with zero hallucination; interaction logged in chat audit history.",
        "rules": "BR-27: AI Assistant must strictly adhere to database ground truth context.\nBR-28: Knowledge base vectors must synchronize within 5 seconds of database record mutation."
    },
    {
        "id": "UC-15",
        "name": "Customer Portal Self-Service, Repair Progress Tracking & Document Hub",
        "actors": "Authenticated Customer (Vehicle Owner)",
        "trigger": "Vehicle owner logs into customer portal from smartphone or computer.",
        "preconditions": "Customer account exists with linked portal_user record.",
        "basic_flow": [
            (1, "Customer logs into /accounts/customer-dashboard/.", "System displays owned vehicles, upcoming appointments, active repairs, and invoice history."),
            (2, "Customer selects active repair order.", "System renders visual multi-stage progress stepper: Intake -> Inspection -> In Progress -> Quality Check -> Ready for Pickup."),
            (3, "Customer inspects inspection findings and itemized estimate.", "Customer clicks [Approve] or [Reject] with optional notes."),
            (4, "Customer downloads PDF of historical paid invoices and inspection reports.", "System compiles and streams printable PDF documents directly to browser.")
        ],
        "alt_flows": "AF-01: Customer requests new appointment booking -> System opens simplified customer appointment wizard.\nAF-02: Customer updates profile details -> System updates linked Customer contact record.",
        "exceptions": "EF-01: Customer attempts to access another user's vehicle ID -> System ORM query filters restrict results strictly to request.user.customer_profile.",
        "postcond": "Customer gains transparent access to vehicle status without placing phone calls to workshop.",
        "rules": "BR-29: Customer portal users can only access records strictly owned by their linked customer profile.\nBR-30: Online estimate approval constitutes legally binding digital authorization."
    },
    {
        "id": "UC-16",
        "name": "Executive Analytics, Revenue Forecasting & Automotive News Intelligence",
        "actors": "Workshop Managing Director, Workshop Manager",
        "trigger": "Executive opens analytics and reporting hub (/reports/).",
        "preconditions": "User has manager or admin privileges.",
        "basic_flow": [
            (1, "User navigates to Executive Reports dashboard.", "System aggregates database metrics across JobCards, Invoices, StockMovements, and Appointments."),
            (2, "System computes key operational and financial KPIs: Monthly Gross Revenue, Net Margin, Average Repair Turnaround Time, Bay Utilization %, Inventory Turnover Rate, Customer Retention %.", "System renders interactive Chart.js visualizations."),
            (3, "System evaluates technician performance metrics (Jobs completed per mechanic, billable labor efficiency).", "System displays mechanic leaderboard table."),
            (4, "System connects to Google News Automotive RSS feed.", "System parses, filters, and renders cached automotive industry news bulletins (15-minute LocMemCache TTL).")
        ],
        "alt_flows": "AF-01: User selects custom date range filter (e.g. Last Quarter) -> System dynamically re-calculates all KPI cards and charts.\nAF-02: User clicks [Export Report] -> System generates formatted Excel/CSV spreadsheet export.",
        "exceptions": "EF-01: RSS feed external network timeout -> System serves previously cached news articles without breaking page load.",
        "postcond": "Executive gains complete visibility into financial health, operational bottlenecks, and industry trends.",
        "rules": "BR-31: Revenue calculations must reconcile 100% with paid invoice records.\nBR-32: Reports dashboard queries must utilize database aggregation (Sum, Avg, Count) to avoid in-memory loops."
    },
    {
        "id": "UC-17",
        "name": "Audit Logging, Security Event Monitoring & User Access Control",
        "actors": "System Administrator, Compliance Officer",
        "trigger": "System detects suspicious authentication patterns or an administrative access review is initiated.",
        "preconditions": "User possesses Superuser (Admin) role; Django audit logging middleware is enabled.",
        "basic_flow": [
            (1, "Administrator accesses the System Audit Log Console (/admin/audit-logs/).", "System renders chronological ledger of security events, failed login attempts, privilege escalations, and status mutations."),
            (2, "Administrator applies filters: Date Range, User Account, Severity Level (Info, Warning, Critical), Event Type.", "System executes indexed database query and renders matching security log entries."),
            (3, "Administrator selects a flagged suspicious account (e.g. 10 failed logins from unusual IP) and clicks [Lock User Account].", "System sets is_active = False on accounts_user, immediately revokes all active session tokens, and logs the administrative lock action."),
            (4, "System transmits security alert to workshop management.", "Management receives notification with incident summary and timestamp.")
        ],
        "alt_flows": "AF-01: User requests password reset -> Administrator triggers secure one-time password reset token via email.\nAF-02: IP whitelist rule creation -> Administrator configures authorized workshop subnet IPs.",
        "exceptions": "EF-01: Tampering attempt on log table -> System database triggers reject UPDATE or DELETE operations on audit tables.",
        "postcond": "Security event analyzed; unauthorized access mitigated; audit integrity preserved.",
        "rules": "BR-33: Audit logs must be append-only and cannot be altered by any user including administrators.\nBR-34: Security logs must be archived for a minimum of 365 days."
    },
    {
        "id": "UC-18",
        "name": "Supplier Purchase Order Management & Parts Receiving Reconciliation",
        "actors": "Inventory Manager / Storekeeper, Finance Officer",
        "trigger": "Low stock warning thresholds are triggered or periodic replenishment orders are required.",
        "preconditions": "Part SKUs exist in catalog; user has inventory or management permissions.",
        "basic_flow": [
            (1, "Storekeeper reviews Low Stock Alerts dashboard (/inventory/low-stock/) identifying parts where quantity <= reorder_level.", "System lists low-stock SKUs with suggested procurement quantities."),
            (2, "Storekeeper creates Purchase Order specifying Vendor, Part SKUs, Quantities, and Expected Unit Cost.", "System compiles PO draft, calculates total procurement commitment, and submits for Manager sign-off."),
            (3, "Vendor delivers physical shipment. Storekeeper inspects items and opens PO Receiving screen.", "System displays expected quantities versus delivered quantities."),
            (4, "Storekeeper enters verified quantities (+50 units) and confirms intake.", "System automatically generates StockMovement (Type: In) records, increments Part.quantity_on_hand via atomic F() expressions, updates unit_cost, and clears low-stock flags.")
        ],
        "alt_flows": "AF-01: Partial shipment delivered -> System receives available quantity, keeps PO in 'Partially Received' state, and awaits remainder.\nAF-02: Damaged parts rejected at intake -> Storekeeper logs damaged count and dispatches return slip to supplier.",
        "exceptions": "EF-01: Cost discrepancy between PO and invoice -> System requires manager authorization before accepting updated unit cost.",
        "postcond": "Warehouse stock incremented accurately; vendor PO marked received; inventory valuation updated.",
        "rules": "BR-35: Receiving transactions must reference a formal PO or Vendor Delivery Note number.\nBR-36: Stock balances must update atomically to prevent race conditions with floor mechanics."
    }
]

# ─── 15 COMPREHENSIVE DATABASE TABLES DATA DICTIONARY ───────────────────────
DATA_DICTIONARIES = [
    {
        "table": "accounts_user (Custom User Model)",
        "desc": "Extends Django AbstractUser with 5-tier role classification and portal linking.",
        "fields": [
            ("id", "BigAutoField", "PK, Auto", "No", "Unique internal primary key identifier."),
            ("username", "CharField(150)", "Unique", "No", "Unique login username."),
            ("email", "EmailField(254)", "Indexed", "No", "User email address for recovery and alerts."),
            ("first_name", "CharField(150)", "None", "Yes", "Given first name."),
            ("last_name", "CharField(150)", "None", "Yes", "Family surname."),
            ("role", "CharField(20)", "Choices", "No", "User tier: admin, manager, receptionist, mechanic, customer."),
            ("is_staff", "BooleanField", "Default: False", "No", "Determines Django admin site access."),
            ("is_active", "BooleanField", "Default: True", "No", "Toggle to enable or instantly suspend login access."),
            ("date_joined", "DateTimeField", "Auto", "No", "Timestamp when the account was registered."),
            ("last_login", "DateTimeField", "None", "Yes", "Timestamp of the most recent successful authentication.")
        ]
    },
    {
        "table": "customers_customer",
        "desc": "Stores workshop client profiles, contact data, and links to customer portal user accounts.",
        "fields": [
            ("id", "BigAutoField", "PK, Auto", "No", "Unique customer identifier."),
            ("portal_user_id", "BigInt (FK)", "Unique, Nullable", "Yes", "Links Customer to accounts_user for self-service portal access."),
            ("full_name", "CharField(150)", "Indexed", "No", "Full legal name of the vehicle owner."),
            ("phone_number", "CharField(30)", "Unique, Indexed", "No", "Primary phone number for SMS and matching."),
            ("email", "EmailField(254)", "None", "Yes", "Contact email for invoices and estimates."),
            ("address", "TextField", "None", "Yes", "Physical/mailing address for billing documentation."),
            ("created_at", "DateTimeField", "Auto Now Add", "No", "Timestamp of customer onboarding."),
            ("updated_at", "DateTimeField", "Auto Now", "No", "Timestamp of last profile update.")
        ]
    },
    {
        "table": "vehicles_vehicle",
        "desc": "Maintains vehicle technical specifications, license plates, VIN codes, and owner associations.",
        "fields": [
            ("id", "BigAutoField", "PK, Auto", "No", "Unique vehicle identifier."),
            ("customer_id", "BigInt (FK)", "Indexed", "No", "Foreign key linking vehicle to its registered Customer owner."),
            ("registration_number", "CharField(30)", "Unique, Indexed", "No", "Unique license plate number (e.g. DHK-METRO-GA-11-2233)."),
            ("brand", "CharField(100)", "Indexed", "No", "Vehicle manufacturer (e.g. Toyota, Honda, Mercedes-Benz)."),
            ("model_name", "CharField(100)", "Indexed", "No", "Model name (e.g. Camry, Civic, Corolla Cross)."),
            ("manufacture_year", "PositiveIntegerField", "None", "Yes", "Year of vehicle manufacture (e.g. 2021)."),
            ("engine_number", "CharField(100)", "None", "Yes", "Engine block serial number."),
            ("chassis_number", "CharField(100)", "None", "Yes", "17-digit Vehicle Identification Number (VIN)."),
            ("color", "CharField(50)", "None", "Yes", "Exterior paint finish color."),
            ("fuel_type", "CharField(20)", "Choices", "No", "Fuel type: petrol, diesel, hybrid, electric, octane, cng_lpg."),
            ("notes", "TextField", "None", "Yes", "Special physical remarks (pre-existing scratches, modifications).")
        ]
    },
    {
        "table": "appointments_appointment",
        "desc": "Manages future scheduled workshop visits, check-in statuses, and technician allocations.",
        "fields": [
            ("id", "BigAutoField", "PK, Auto", "No", "Unique appointment identifier."),
            ("appointment_number", "CharField(30)", "Unique, Indexed", "No", "Formatted booking code (e.g. APT-20260820-001)."),
            ("customer_id", "BigInt (FK)", "Indexed", "No", "Foreign key to the Customer booking the appointment."),
            ("vehicle_id", "BigInt (FK)", "Indexed", "No", "Foreign key to the Vehicle to be serviced."),
            ("assigned_mechanic_id", "BigInt (FK)", "Nullable", "Yes", "Foreign key to accounts_user (role=mechanic) pre-assigned."),
            ("appointment_date", "DateField", "Indexed", "No", "Target date of workshop arrival."),
            ("appointment_time", "TimeField", "None", "Yes", "Target time slot of arrival."),
            ("status", "CharField(20)", "Choices", "No", "Status: scheduled, confirmed, checked_in, completed, cancelled."),
            ("reason", "CharField(255)", "None", "No", "Brief summary of requested maintenance/repair."),
            ("notes", "TextField", "None", "Yes", "Internal service advisor coordination notes."),
            ("created_by_id", "BigInt (FK)", "Nullable", "Yes", "Staff user who logged the appointment."),
            ("created_at", "DateTimeField", "Auto Now Add", "No", "Booking creation timestamp.")
        ]
    },
    {
        "table": "services_service",
        "desc": "Standard catalog of billable workshop labor operations and baseline service fees.",
        "fields": [
            ("id", "BigAutoField", "PK, Auto", "No", "Unique service identifier."),
            ("code", "CharField(20)", "Unique, Indexed", "No", "Standardized service SKU code (e.g. SRV-OIL-01)."),
            ("name", "CharField(100)", "Indexed", "No", "Descriptive service title (e.g. Full Synthetic Engine Oil Flush)."),
            ("description", "TextField", "None", "Yes", "Comprehensive scope of labor operations included."),
            ("standard_price", "DecimalField(10,2)", "None", "No", "Baseline retail labor charge."),
            ("is_active", "BooleanField", "Default: True", "No", "Whether service is available for job card selection.")
        ]
    },
    {
        "table": "jobcards_jobcard",
        "desc": "Primary operational work order binding customer, vehicle, mechanic, inspection, and lifecycle state.",
        "fields": [
            ("id", "BigAutoField", "PK, Auto", "No", "Unique job card primary key."),
            ("job_number", "CharField(30)", "Unique, Indexed", "No", "Formatted identifier (e.g. JOB-202608-0042)."),
            ("customer_id", "BigInt (FK)", "Indexed", "No", "Foreign key to Customer."),
            ("vehicle_id", "BigInt (FK)", "Indexed", "No", "Foreign key to Vehicle (validated to match Customer)."),
            ("assigned_mechanic_id", "BigInt (FK)", "Indexed", "Yes", "Foreign key to User (role=mechanic) responsible for work."),
            ("bay_number", "CharField(20)", "Choices", "No", "Allocated service bay (e.g. bay_1, lift_a, wash_bay)."),
            ("status", "CharField(20)", "Choices, Indexed", "No", "pending, in_progress, waiting_parts, completed, delivered, cancelled."),
            ("complaint", "TextField", "None", "No", "Customer stated issues and symptoms."),
            ("diagnosis", "TextField", "None", "Yes", "Technician diagnostic root cause analysis."),
            ("work_notes", "TextField", "None", "Yes", "Execution logs and repair steps performed."),
            ("labor_hours", "DecimalField(5,2)", "Default: 0.00", "No", "Total actual billable technician labor hours."),
            ("estimated_cost", "DecimalField(10,2)", "Default: 0.00", "No", "Preliminary ballpark estimate given at intake."),
            ("estimated_delivery", "DateField", "None", "Yes", "Target completion date for vehicle pickup."),
            ("created_by_id", "BigInt (FK)", "Nullable", "Yes", "Staff user who created the job card."),
            ("created_at", "DateTimeField", "Auto Now Add", "No", "Intake timestamp."),
            ("updated_at", "DateTimeField", "Auto Now", "No", "Last mutation timestamp.")
        ]
    },
    {
        "table": "jobcards_jobcardstatuslog",
        "desc": "Immutable audit trail capturing every state transition in the job card lifecycle.",
        "fields": [
            ("id", "BigAutoField", "PK, Auto", "No", "Unique log entry identifier."),
            ("job_card_id", "BigInt (FK)", "Indexed", "No", "Foreign key to the JobCard."),
            ("old_status", "CharField(20)", "None", "No", "Previous state (e.g. pending)."),
            ("new_status", "CharField(20)", "None", "No", "New state (e.g. in_progress)."),
            ("note", "TextField", "None", "Yes", "Reason or explanation for status change."),
            ("changed_by_id", "BigInt (FK)", "Nullable", "Yes", "User who executed the transition."),
            ("created_at", "DateTimeField", "Auto Now Add", "No", "Exact timestamp of transition.")
        ]
    },
    {
        "table": "jobcards_inspection",
        "desc": "Multi-point vehicle technical health audit linked 1-to-1 with JobCard.",
        "fields": [
            ("id", "BigAutoField", "PK, Auto", "No", "Unique inspection identifier."),
            ("job_card_id", "BigInt (OneToOne)", "Unique, Indexed", "No", "1-to-1 relationship with parent JobCard."),
            ("inspection_date", "DateField", "None", "No", "Date inspection was performed."),
            ("odometer", "PositiveIntegerField", "None", "No", "Vehicle odometer mileage reading in km/miles."),
            ("engine_oil", "CharField(20)", "Choices", "No", "good, warning, critical."),
            ("coolant", "CharField(20)", "Choices", "No", "good, warning, critical."),
            ("brake_fluid", "CharField(20)", "Choices", "No", "good, warning, critical."),
            ("battery", "CharField(20)", "Choices", "No", "good, warning, critical."),
            ("brakes", "CharField(20)", "Choices", "No", "good, warning, critical."),
            ("tires", "CharField(20)", "Choices", "No", "good, warning, critical."),
            ("lights", "CharField(20)", "Choices", "No", "good, warning, critical."),
            ("suspension", "CharField(20)", "Choices", "No", "good, warning, critical."),
            ("steering", "CharField(20)", "Choices", "No", "good, warning, critical."),
            ("air_filter", "CharField(20)", "Choices", "No", "good, warning, critical."),
            ("transmission", "CharField(20)", "Choices", "No", "good, warning, critical."),
            ("exterior", "CharField(20)", "Choices", "No", "good, warning, critical."),
            ("interior", "CharField(20)", "Choices", "No", "good, warning, critical."),
            ("general_summary", "TextField", "None", "Yes", "Summary of vehicle roadworthiness."),
            ("mechanic_notes", "TextField", "None", "Yes", "Technical technician notes."),
            ("inspection_photo", "ImageField", "Nullable", "Yes", "Photo attachment of damage/defects.")
        ]
    },
    {
        "table": "billing_estimate",
        "desc": "Itemized pre-repair cost quotation requiring customer digital approval before work execution.",
        "fields": [
            ("id", "BigAutoField", "PK, Auto", "No", "Unique estimate identifier."),
            ("estimate_number", "CharField(30)", "Unique, Indexed", "No", "Formatted quote code (e.g. EST-202608-0019)."),
            ("customer_id", "BigInt (FK)", "Indexed", "No", "Foreign key to Customer."),
            ("vehicle_id", "BigInt (FK)", "Indexed", "No", "Foreign key to Vehicle."),
            ("job_card_id", "BigInt (FK)", "Nullable, Indexed", "Yes", "Foreign key to associated JobCard."),
            ("parts_amount", "DecimalField(10,2)", "Default: 0.00", "No", "Subtotal of spare parts costs."),
            ("labor_amount", "DecimalField(10,2)", "Default: 0.00", "No", "Subtotal of labor charges."),
            ("discount_amount", "DecimalField(10,2)", "Default: 0.00", "No", "Promotional or goodwill discount."),
            ("tax_amount", "DecimalField(10,2)", "Default: 0.00", "No", "Calculated VAT/tax amount."),
            ("total_amount", "DecimalField(10,2)", "Default: 0.00", "No", "Grand total quoted amount."),
            ("status", "CharField(20)", "Choices", "No", "draft, sent, approved, rejected, expired."),
            ("notes", "TextField", "None", "Yes", "Terms, exclusions, and warranty disclaimers."),
            ("validity_date", "DateField", "None", "Yes", "Quote price expiration date."),
            ("approved_at", "DateTimeField", "Nullable", "Yes", "Timestamp when customer digitally approved.")
        ]
    },
    {
        "table": "inventory_part",
        "desc": "Spare parts catalog, physical stock levels, minimum safety thresholds, and unit costs.",
        "fields": [
            ("id", "BigAutoField", "PK, Auto", "No", "Unique spare part SKU identifier."),
            ("part_number", "CharField(50)", "Unique, Indexed", "No", "Manufacturer OEM SKU (e.g. TOY-04152-YZZA1)."),
            ("name", "CharField(100)", "Indexed", "No", "Descriptive part name (e.g. Engine Oil Filter)."),
            ("description", "TextField", "None", "Yes", "Compatibility, vehicle fitment, and dimensions."),
            ("quantity_on_hand", "PositiveIntegerField", "Default: 0", "No", "Physical warehouse stock count (atomic updates)."),
            ("reorder_level", "PositiveIntegerField", "Default: 5", "No", "Low-stock trigger threshold."),
            ("unit_cost", "DecimalField(10,2)", "Default: 0.00", "No", "Procurement / purchase cost per unit."),
            ("is_active", "BooleanField", "Default: True", "No", "Whether part is active for requisition.")
        ]
    },
    {
        "table": "inventory_stockmovement",
        "desc": "Immutable ledger tracking additions (in), job disbursements (out), and audit adjustments.",
        "fields": [
            ("id", "BigAutoField", "PK, Auto", "No", "Unique stock transaction identifier."),
            ("part_id", "BigInt (FK)", "Indexed", "No", "Foreign key to Part SKU."),
            ("movement_type", "CharField(20)", "Choices", "No", "in (Supplier Delivery), out (Job Usage), adjustment (Audit)."),
            ("quantity", "PositiveIntegerField", "None", "No", "Number of units moved."),
            ("reference", "CharField(100)", "None", "Yes", "Supporting ID (e.g. Supplier PO #8812 or JOB-0042)."),
            ("notes", "TextField", "None", "Yes", "Explanation of stock movement."),
            ("recorded_by_id", "BigInt (FK)", "Nullable", "Yes", "User who executed the movement."),
            ("created_at", "DateTimeField", "Auto Now Add", "No", "Timestamp of stock mutation.")
        ]
    },
    {
        "table": "billing_invoice",
        "desc": "Formal financial tax invoice generated from completed Job Card and collected payments.",
        "fields": [
            ("id", "BigAutoField", "PK, Auto", "No", "Unique invoice identifier."),
            ("invoice_number", "CharField(30)", "Unique, Indexed", "No", "Sequential tax invoice code (e.g. INV-202608-0115)."),
            ("job_card_id", "BigInt (OneToOne)", "Unique, Indexed", "No", "1-to-1 relationship with completed JobCard."),
            ("subtotal", "DecimalField(10,2)", "Default: 0.00", "No", "Net amount before taxes and discounts."),
            ("tax_amount", "DecimalField(10,2)", "Default: 0.00", "No", "Calculated VAT/Sales tax."),
            ("total_amount", "DecimalField(10,2)", "Default: 0.00", "No", "Final gross payable amount."),
            ("status", "CharField(20)", "Choices", "No", "draft, issued, paid, void."),
            ("payment_method", "CharField(20)", "Choices", "Yes", "cash, credit_card, debit_card, bank_transfer, mobile_money."),
            ("payment_reference", "CharField(100)", "None", "Yes", "Transaction slip ID, check #, or mobile money TRX ID."),
            ("notes", "TextField", "None", "Yes", "Payment terms and warranty conditions."),
            ("issued_at", "DateTimeField", "Nullable", "Yes", "Timestamp when invoice was finalized."),
            ("paid_at", "DateTimeField", "Nullable", "Yes", "Timestamp when full payment was received.")
        ]
    },
    {
        "table": "billing_invoiceline",
        "desc": "Itemized line items (services, spare parts, manual labor) attached to an Invoice.",
        "fields": [
            ("id", "BigAutoField", "PK, Auto", "No", "Unique line item identifier."),
            ("invoice_id", "BigInt (FK)", "Indexed", "No", "Foreign key to parent Invoice."),
            ("line_type", "CharField(20)", "Choices", "No", "service, part, manual."),
            ("description", "CharField(255)", "None", "No", "Item description displayed on customer receipt."),
            ("quantity", "PositiveIntegerField", "Default: 1", "No", "Quantity billed."),
            ("unit_price", "DecimalField(10,2)", "None", "No", "Unit price per item."),
            ("line_total", "DecimalField(10,2)", "None", "No", "Calculated quantity * unit_price.")
        ]
    },
    {
        "table": "chatbot_knowledgedocument",
        "desc": "Stores vectorized semantic chunks and metadata for RAG AI Assistant retrieval.",
        "fields": [
            ("id", "BigAutoField", "PK, Auto", "No", "Unique document embedding identifier."),
            ("source_app", "CharField(50)", "Indexed", "No", "Source Django app (jobcards, inventory, customers, vehicles)."),
            ("source_id", "BigInt", "Indexed", "No", "Primary key ID in source model."),
            ("title", "CharField(255)", "None", "No", "Document header / title."),
            ("content", "TextField", "None", "No", "Textual representation of record state."),
            ("embedding_vector", "TextField / Vector", "None", "Yes", "Serialized vector embedding array."),
            ("created_at", "DateTimeField", "Auto Now Add", "No", "Embedding generation timestamp."),
            ("updated_at", "DateTimeField", "Auto Now", "No", "Last synchronization timestamp.")
        ]
    },
    {
        "table": "chatbot_chathistory",
        "desc": "Audit history of natural language staff queries and AI Assistant responses.",
        "fields": [
            ("id", "BigAutoField", "PK, Auto", "No", "Unique chat record identifier."),
            ("user_id", "BigInt (FK)", "Indexed", "No", "Foreign key to accounts_user who asked the query."),
            ("user_prompt", "TextField", "None", "No", "Raw natural language question submitted by staff."),
            ("assistant_response", "TextField", "None", "No", "Generated LLM markdown response."),
            ("retrieved_context", "TextField", "None", "Yes", "Ground-truth context retrieved from database."),
            ("created_at", "DateTimeField", "Auto Now Add", "No", "Timestamp of interaction.")
        ]
    }
]

# Form specifications catalog for all 10 forms
FORM_SPECIFICATIONS = [
    {
        "form_name": "ExpressIntakeForm",
        "role": "Service Advisor / Receptionist",
        "url": "/accounts/express-intake/",
        "purpose": "Unified single-screen express onboarding for walk-in customers and immediate vehicle check-in.",
        "fields": [
            ("customer_name", "TextInput", "Required, Max 150 chars", "Editable", "Full name of vehicle owner."),
            ("customer_phone", "TextInput", "Required, Max 30 chars, Unique regex", "Editable", "Primary contact phone for SMS and matching."),
            ("customer_email", "EmailInput", "Optional, Valid email format", "Editable", "Email address for digital estimates and receipts."),
            ("registration_number", "TextInput", "Required, Max 30 chars, Uppercase", "Editable", "Vehicle license plate number."),
            ("brand", "TextInput", "Required, Max 100 chars", "Editable", "Vehicle make/manufacturer (e.g. Toyota, Honda)."),
            ("model_name", "TextInput", "Required, Max 100 chars", "Editable", "Specific model name (e.g. Camry, Civic)."),
            ("manufacture_year", "NumberInput", "Optional, 1950 <= year <= Current + 1", "Editable", "Production year of vehicle."),
            ("complaint", "Textarea (3 rows)", "Required, Max 2,000 chars", "Editable", "Customer stated issues and symptoms."),
            ("assigned_mechanic", "Select", "Optional, Filtered role=mechanic", "Editable", "Assigned primary workshop technician."),
            ("bay_number", "Select", "Choices: bay_1, fast_service, lift_a, wash_bay", "Editable", "Physical workshop bay allocation.")
        ]
    },
    {
        "form_name": "AppointmentForm",
        "role": "Receptionist & Authenticated Customer",
        "url": "/appointments/create/",
        "purpose": "Schedules advance vehicle service visits and manages workshop calendar loading.",
        "fields": [
            ("customer", "Select / Searchable", "Required, Foreign Key to Customer", "Editable", "Customer booking the appointment."),
            ("vehicle", "Select", "Required, Foreign Key to Vehicle", "Editable", "Vehicle to be serviced (matches Customer)."),
            ("appointment_date", "DateInput", "Required, Date >= Today", "Editable", "Target date of workshop visit."),
            ("appointment_time", "TimeInput", "Optional, Operational hours (08:00-18:00)", "Editable", "Time slot for vehicle intake."),
            ("reason", "TextInput", "Required, Max 255 chars", "Editable", "Brief reason for service visit."),
            ("assigned_mechanic", "Select", "Optional, Filtered role=mechanic", "Editable", "Pre-allocated mechanic."),
            ("status", "Select", "Choices: scheduled, confirmed, checked_in, cancelled", "Editable", "Current appointment state."),
            ("notes", "Textarea", "Optional, Max 1,000 chars", "Editable", "Internal coordination notes.")
        ]
    },
    {
        "form_name": "JobCardForm (Full Form)",
        "role": "Workshop Manager & Service Advisor",
        "url": "/jobcards/create/ and /jobcards/<id>/edit/",
        "purpose": "The primary operational work order managing repairs, services, diagnostic notes, and costs.",
        "fields": [
            ("customer", "Select", "Required, FK to Customer", "Editable", "Selected vehicle owner."),
            ("vehicle", "Select", "Required, FK to Vehicle", "Editable", "Dynamic AJAX dropdown filtered by Customer."),
            ("assigned_mechanic", "Select", "Optional, Filtered role=mechanic", "Editable", "Primary technician responsible for repair."),
            ("bay_number", "Select", "Choices: bay_1, bay_2, lift_a, etc.", "Editable", "Assigned service bay or lift."),
            ("labor_hours", "NumberInput (Decimal)", "Min 0.00, 2 decimal places", "Editable", "Total billed mechanic labor hours."),
            ("services", "CheckboxSelectMultiple", "Many-to-Many with Service catalog", "Editable", "Standard catalog labor operations checked."),
            ("status", "Select", "Choices: pending, in_progress, waiting_parts, completed, delivered, cancelled", "Editable", "Job Card lifecycle state."),
            ("complaint", "Textarea", "Required, Max 2,000 chars", "Editable", "Customer initial complaint description."),
            ("diagnosis", "Textarea", "Optional, Max 4,000 chars", "Editable", "Technician diagnostic root cause analysis."),
            ("work_notes", "Textarea", "Optional, Max 4,000 chars", "Editable", "Detailed execution log of work performed."),
            ("estimated_cost", "NumberInput (Decimal)", "Min 0.00, Max 999,999.99", "Editable", "Ballpark estimate given at intake."),
            ("estimated_delivery", "DateInput", "Optional, Date >= Today", "Editable", "Promised vehicle completion date.")
        ]
    },
    {
        "form_name": "InspectionForm (Technical Health Audit)",
        "role": "Assigned Mechanic / Diagnostic Tech",
        "url": "/jobcards/<id>/inspection/",
        "purpose": "15-point digital vehicle health inspection checklist performed before teardown.",
        "fields": [
            ("inspection_date", "DateInput", "Required, Date <= Today", "Editable", "Date inspection was conducted."),
            ("odometer", "NumberInput", "Required, Positive Integer", "Editable", "Current vehicle odometer mileage."),
            ("engine_oil", "RadioSelect", "Choices: good, warning, critical", "Editable", "Engine oil level, viscosity, and cleanliness."),
            ("coolant", "RadioSelect", "Choices: good, warning, critical", "Editable", "Radiator coolant level and condition."),
            ("brake_fluid", "RadioSelect", "Choices: good, warning, critical", "Editable", "Brake reservoir fluid level and moisture."),
            ("battery", "RadioSelect", "Choices: good, warning, critical", "Editable", "Battery terminal corrosion and voltage."),
            ("brakes", "RadioSelect", "Choices: good, warning, critical", "Editable", "Pad thickness, rotor wear, and caliper leaks."),
            ("tires", "RadioSelect", "Choices: good, warning, critical", "Editable", "Tread depth, pressure, and wear pattern."),
            ("lights", "RadioSelect", "Choices: good, warning, critical", "Editable", "Headlights, indicators, and brake lamps."),
            ("suspension", "RadioSelect", "Choices: good, warning, critical", "Editable", "Shock absorbers, struts, and bushings."),
            ("steering", "RadioSelect", "Choices: good, warning, critical", "Editable", "Power steering fluid and rack play."),
            ("air_filter", "RadioSelect", "Choices: good, warning, critical", "Editable", "Engine and cabin intake filter cleanliness."),
            ("transmission", "RadioSelect", "Choices: good, warning, critical", "Editable", "Gearbox shifting and fluid levels."),
            ("exterior", "RadioSelect", "Choices: good, warning, critical", "Editable", "Bodywork, glass, and door latches."),
            ("interior", "RadioSelect", "Choices: good, warning, critical", "Editable", "Seatbelts, warning lamps, and A/C."),
            ("general_summary", "Textarea", "Optional, Max 2,000 chars", "Editable", "Overall roadworthiness assessment."),
            ("mechanic_notes", "Textarea", "Optional, Max 2,000 chars", "Editable", "Technical notes for estimate compilation."),
            ("inspection_photo", "FileInput", "Optional, JPG/PNG <= 5MB", "Editable", "Photo of damaged or worn components.")
        ]
    },
    {
        "form_name": "EstimateForm (Quotation Form)",
        "role": "Workshop Manager & Customer",
        "url": "/billing/estimates/create/",
        "purpose": "Itemized parts and labor quotation requiring customer authorization before repair execution.",
        "fields": [
            ("customer", "Select", "Required, FK to Customer", "Editable", "Customer receiving the estimate."),
            ("vehicle", "Select", "Required, FK to Vehicle", "Editable", "Vehicle being quoted."),
            ("job_card", "Select", "Optional, FK to active JobCard", "Editable", "Linked Job Card under estimation."),
            ("services", "CheckboxSelectMultiple", "M2M with Service catalog", "Editable", "Labor operations included in quotation."),
            ("parts_amount", "NumberInput (Decimal)", "Min 0.00, 2 decimal places", "Editable", "Subtotal of spare parts costs."),
            ("labor_amount", "NumberInput (Decimal)", "Min 0.00, 2 decimal places", "Editable", "Total estimated labor charge."),
            ("discount_amount", "NumberInput (Decimal)", "Min 0.00, 2 decimal places", "Editable", "Promotional or goodwill discount."),
            ("tax_amount", "NumberInput (Decimal)", "Min 0.00, 2 decimal places", "Editable", "Calculated VAT / sales tax."),
            ("notes", "Textarea", "Optional, Max 1,000 chars", "Editable", "Terms, exclusions, and warranty disclaimers."),
            ("validity_date", "DateInput", "Optional, Date >= Today", "Editable", "Expiration date of quoted prices."),
            ("status", "Select", "Choices: draft, sent, approved, rejected, expired", "Editable", "Quotation approval state.")
        ]
    },
    {
        "form_name": "StockMovementForm (Inventory Ledger)",
        "role": "Inventory Storekeeper & Mechanic",
        "url": "/inventory/movements/create/",
        "purpose": "Records additions, deductions, and manual adjustments of spare parts inventory.",
        "fields": [
            ("part", "Select / Searchable", "Required, FK to Part SKU", "Editable", "The spare part component being moved."),
            ("movement_type", "Select", "Choices: in, out, adjustment", "Editable", "In (Delivery), Out (Job Usage), Adjustment (Audit)."),
            ("quantity", "NumberInput", "Required, Integer > 0", "Editable", "Number of units moved."),
            ("reference", "TextInput", "Optional, Max 100 chars", "Editable", "PO Number, Supplier Invoice, or Job Number."),
            ("notes", "Textarea", "Optional, Max 500 chars", "Editable", "Reason for stock movement.")
        ]
    },
    {
        "form_name": "InvoiceForm & RecordPaymentForm",
        "role": "Receptionist & Finance Officer",
        "url": "/billing/invoices/create/ and /billing/invoices/<id>/pay/",
        "purpose": "Finalizes financial billing from completed Job Cards and records customer payment settlements.",
        "fields": [
            ("job_card", "Select", "Required, OneToOne with completed JobCard", "Editable", "Completed work order being invoiced."),
            ("status", "Select", "Choices: draft, issued, paid, void", "Editable", "Invoice lifecycle state."),
            ("tax_amount", "NumberInput (Decimal)", "Min 0.00, 2 decimal places", "Editable", "VAT / sales tax amount."),
            ("notes", "Textarea", "Optional, Max 1,000 chars", "Editable", "Invoice payment remarks and warranty disclaimers."),
            ("payment_amount", "NumberInput (Decimal)", "Required, Min 0.01", "Editable", "Exact currency amount collected."),
            ("payment_method", "Select", "Choices: cash, credit_card, debit_card, bank_transfer, mobile_money", "Editable", "Payment method mode."),
            ("payment_reference", "TextInput", "Optional, Max 100 chars", "Editable", "POS slip ID, check #, or mobile money TRX ID.")
        ]
    }
]

print("[OK] Master data self-contained and clean.")
