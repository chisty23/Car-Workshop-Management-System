# Car Workshop Management System (CWMS)
## Software Requirements Specification (SRS)
**Version:** 1.0  
**Status:** Approved Baseline  
**Prepared by:** Lead Enterprise Systems Architect & Senior Requirements Engineering Directorate  
**Organization:** Automotive Solutions Ltd. & Central Engineering Board  
**Date:** August 20, 2026  
**Standard:** IEEE Std 830-1998 / ISO/IEC/IEEE 29148:2018 Standard for Software Life Cycle Processes  

---

## Document Sign-Off & Approvals

| Role / Title | Department / Organization | Status | Date |
| :--- | :--- | :--- | :--- |
| Managing Director | Automotive Solutions Ltd. | APPROVED | 2026-08-20 |
| Lead Systems Architect | Enterprise Architecture Board | APPROVED | 2026-08-20 |
| Product Manager / BA | Product Strategy Division | APPROVED | 2026-08-19 |
| Lead QA & Security | Testing Directorate | APPROVED | 2026-08-20 |
| Workshop Floor Manager | Operations Division | APPROVED | 2026-08-18 |

---

## Revision History & Baseline Milestones

| Author / Role | Date | Reason For Changes | Version | Approval Date |
| :--- | :--- | :--- | :--- | :--- |
| Lead Systems Architect | 2026-08-01 | Initial Draft Baseline, Core Operational Scope, and Domain Architecture | 0.1 | 2026-08-02 |
| Senior Requirements Engineer | 2026-08-06 | Added Express Vehicle Intake, Bay Dispatch, and Multi-Point Inspection Checklists | 0.3 | 2026-08-07 |
| Lead Database Architect | 2026-08-10 | Formalized PostgreSQL Data Dictionaries, Atomic F() Stock Movements, and Constraints | 0.5 | 2026-08-11 |
| AI / ML Solutions Engineer | 2026-08-14 | Integrated RAG Knowledge Pipeline, Vector Embeddings, and Chatbot Intent Retrieval | 0.7 | 2026-08-15 |
| Financial Systems Analyst | 2026-08-17 | Added Quotation Approval, Tax Invoice Generation, and Payment Reconciliation Workflows | 0.9 | 2026-08-18 |
| Product Owner & QA Lead | 2026-08-20 | Comprehensive 40+ Page Review, Traceability Verification, and Baseline Approval | 1.0 | 2026-08-20 |

---

## Table of Contents
1. [Introduction](#1-introduction)
2. [Overall Description](#2-overall-description)
3. [External Interface Requirements](#3-external-interface-requirements)
4. [Domain Model & Complete Data Dictionary](#4-domain-model--complete-database-data-dictionary)
5. [System Features & Detailed Use Cases](#5-system-features--detailed-use-cases)
6. [Other Non-Functional Requirements](#6-other-non-functional-requirements)
7. [Operational, Maintenance & Legal Requirements](#7-operational-maintenance--legal-requirements)
- [Appendix A: Comprehensive Domain Glossary](#appendix-a-comprehensive-domain-glossary)
- [Appendix C: Complete UI Form Field Catalog](#appendix-c-complete-ui-form-field-catalog)
- [Appendix D: Requirements Traceability Matrix](#appendix-d-requirements-traceability-matrix)
- [Appendix E: To Be Determined (TBD) List](#appendix-e-to-be-determined-tbd-list)

---

# 1. Introduction
### 1.1 Purpose & Strategic Objectives
This Software Requirements Specification (SRS) establishes the formal functional, non-functional, and architectural requirements for the **Car Workshop Management System (CWMS) v1.0**.
- **Operational Efficiency:** Zero-loss workflow tracking across intake, diagnosis, repair, and delivery.
- **Inventory Precision:** Atomic database expressions preventing negative stock counts.
- **Customer Transparency:** Dedicated self-service portal for tracking and digital estimate approvals.
- **AI-Powered Intelligence:** RAG assistant answering staff inquiries from real-time database vectors.

### 1.2 Document Conventions & Notation
Complies with IEEE Std 830-1998 and ISO/IEC/IEEE 29148:2018. RFC 2119 requirement keywords are enforced.

### 1.3 Intended Audience & Stakeholder Matrix
| ID | Stakeholder Group | Description & System Focus |
| :--- | :--- | :--- |
| **S-01** | **Workshop Managing Director** | Strategic oversight, business revenue targets, gross margin reports, executive KPI dashboards, and high-level ROI monitoring. |
| **S-02** | **Workshop Floor Manager** | Day-to-day workshop coordination, job card dispatching, mechanic workbench balancing, estimate approvals, and bay management. |
| **S-03** | **Service Advisor / Receptionist** | Customer greeting, express vehicle intake, phone/online appointment triage, repair status updates, invoice creation, and payment collection. |
| **S-04** | **Senior Diagnostic Technician** | Technical vehicle diagnostic teardown, multi-point health audits, OBD-II code logging, and specialized component repair. |
| **S-05** | **Junior Technician / Mechanic** | Routine periodic servicing, fluid flushes, brake pad replacement, tyre balancing, and work execution logging. |
| **S-06** | **Inventory / Parts Storekeeper** | Spare parts warehouse procurement, stock movement ledger logging, vendor PO receiving, and minimum reorder alert management. |
| **S-07** | **Finance Officer / Accountant** | Tax/VAT compliance, payment reconciliation, accounts receivable, voided invoice auditing, and revenue ledger exports. |
| **S-08** | **Vehicle Owner (Customer)** | Self-service online appointment booking, digital cost estimate review and approval, live repair progress tracking, and receipt downloads. |
| **S-09** | **Software Development Team** | Implementation of Django MVT apps, REST API endpoints, PostgreSQL schema optimizations, and RAG AI embedding sync signals. |
| **S-10** | **Quality Assurance & Test Team** | Test case design, automated boundary validation, load testing, security vulnerability auditing, and UAT compliance verification. |

### 1.4 Product Scope & Business Value Drivers
CWMS replaces fragmented paper tickets with an integrated digital workflow connecting all workshop bay operations.

### 1.5 Applicable Standards & References
1. IEEE Std 830-1998: Recommended Practice for Software Requirements Specifications.
2. Django 6.0 Web Framework Documentation & DRF Standards.
3. PostgreSQL 16 ACID Transaction & Concurrency Documentation.
4. OWASP Top 10 Web Application Security Vulnerabilities.

---

# 2. Overall Description
### 2.1 Product Perspective & Context Architecture
Standalone Django MVT web application serving Service Advisors, Technicians, Storekeepers, Managers, and Vehicle Owners over HTTPS.

### 2.2 Detailed Product Functions Breakdown
1. **Authentication & RBAC:** 5 user tiers (Admin, Manager, Receptionist, Mechanic, Customer).
2. **Customer & Fleet Management:** Comprehensive profiles with VIN/chassis tracking.
3. **Appointment Scheduling:** Calendar queue and express intake.
4. **Job Card Lifecycle:** 6-stage workflow with immutable status logs.
5. **Multi-Point Inspection:** 15-category vehicle health audit.
6. **Quotations & Estimates:** Itemized parts and labor quotations requiring customer digital approval.
7. **Inventory Control:** Atomic stock decrements via `F()` expressions.
8. **Invoicing & Payments:** Tax receipts, VAT calculation, and payment logging.
9. **Executive Analytics:** Revenue KPIs and Google News RSS feed.
10. **RAG AI Assistant:** Context-aware operational chat assistance.

### 2.3 User Classes, Personas & Detailed Characteristics
| ID | User Class | Persona & Access Scope |
| :--- | :--- | :--- |
| **U-01** | **System Administrator** | Superuser with full architectural authority. Configures database connections, manages user accounts and roles, monitors system audit logs, configures environment variables, executes disaster recovery backups, and manages RAG vector index rebuilds. Frequency: Daily administrative checks. |
| **U-02** | **Workshop Manager** | Operational leader with elevated operational and financial permissions. Assigns incoming job cards to technicians, reallocates service bays, reviews and authorizes high-value cost quotations, overrides parts requisitions, and inspects monthly profit/loss reports. Frequency: Continuous daily usage. |
| **U-03** | **Receptionist / Service Advisor** | Front-desk operative managing client interactions. Onboards new customers, registers vehicle profiles, schedules appointments, performs express check-in, initiates draft job cards, compiles invoices, receives payments (cash, card, mobile wallet), and issues tax receipts. Frequency: High-frequency daily usage. |
| **U-04** | **Mechanic / Technician** | Workshop floor operative focused on vehicle maintenance. Accesses dedicated workbench interface, fills multi-point digital inspection forms, logs actual labor hours, records diagnostic findings, and requests spare parts from warehouse stock. Frequency: Continuous shop-floor tablet usage. |
| **U-05** | **Inventory Manager / Storekeeper** | Parts logistics officer. Tracks physical warehouse inventory, logs supplier deliveries (Stock In), records job card part disbursements (Stock Out), conducts manual stock count adjustments, sets safety stock thresholds, and monitors unit procurement costs. Frequency: Regular daily usage. |
| **U-06** | **Authenticated Customer** | External vehicle owner using self-service portal. Views owned vehicle profiles, schedules appointments, inspects real-time repair progress steppers, reviews itemized cost estimates (approving or rejecting line items), and downloads historical PDF invoices. Frequency: Periodic / as needed per service visit. |

### 2.4 Operating Environment
- **Server OS:** Ubuntu Server 22.04/24.04 LTS / Windows Server 2022.
- **Runtime:** Python 3.12+, Django 6.0.6.
- **Database:** PostgreSQL 15+.
- **Browsers:** Modern Chrome, Firefox, Safari, Edge.

### 2.5 Design, Architecture & Implementation Constraints
- Atomic concurrency locks on stock quantities.
- CSRF and `@role_required` access controls on all endpoints.

---

# 3. External Interface Requirements
### 3.1 User Interfaces & Glassmorphism Design System
Dark Theme with glassmorphism visual tokens (`#0F172A` background, frosted glass cards, cyan accents, responsive mobile navigation).
### 3.2 Hardware Interfaces
ESC/POS 80mm thermal receipt printers, network laser printers, USB barcode scanners.
### 3.3 Software Interfaces
PostgreSQL 16 via psycopg3, OpenRouter/OpenAI REST API, Google News RSS.

---

# 4. Domain Model & Complete Database Data Dictionary

### Table: `accounts_user (Custom User Model)`
**Description:** Extends Django AbstractUser with 5-tier role classification and portal linking.

| Field Name | Data Type | Constraints / Index | Null | Description & Rules |
| :--- | :--- | :--- | :--- | :--- |
| **id** | `BigAutoField` | PK, Auto | No | Unique internal primary key identifier. |
| **username** | `CharField(150)` | Unique | No | Unique login username. |
| **email** | `EmailField(254)` | Indexed | No | User email address for recovery and alerts. |
| **first_name** | `CharField(150)` | None | Yes | Given first name. |
| **last_name** | `CharField(150)` | None | Yes | Family surname. |
| **role** | `CharField(20)` | Choices | No | User tier: admin, manager, receptionist, mechanic, customer. |
| **is_staff** | `BooleanField` | Default: False | No | Determines Django admin site access. |
| **is_active** | `BooleanField` | Default: True | No | Toggle to enable or instantly suspend login access. |
| **date_joined** | `DateTimeField` | Auto | No | Timestamp when the account was registered. |
| **last_login** | `DateTimeField` | None | Yes | Timestamp of the most recent successful authentication. |

### Table: `customers_customer`
**Description:** Stores workshop client profiles, contact data, and links to customer portal user accounts.

| Field Name | Data Type | Constraints / Index | Null | Description & Rules |
| :--- | :--- | :--- | :--- | :--- |
| **id** | `BigAutoField` | PK, Auto | No | Unique customer identifier. |
| **portal_user_id** | `BigInt (FK)` | Unique, Nullable | Yes | Links Customer to accounts_user for self-service portal access. |
| **full_name** | `CharField(150)` | Indexed | No | Full legal name of the vehicle owner. |
| **phone_number** | `CharField(30)` | Unique, Indexed | No | Primary phone number for SMS and matching. |
| **email** | `EmailField(254)` | None | Yes | Contact email for invoices and estimates. |
| **address** | `TextField` | None | Yes | Physical/mailing address for billing documentation. |
| **created_at** | `DateTimeField` | Auto Now Add | No | Timestamp of customer onboarding. |
| **updated_at** | `DateTimeField` | Auto Now | No | Timestamp of last profile update. |

### Table: `vehicles_vehicle`
**Description:** Maintains vehicle technical specifications, license plates, VIN codes, and owner associations.

| Field Name | Data Type | Constraints / Index | Null | Description & Rules |
| :--- | :--- | :--- | :--- | :--- |
| **id** | `BigAutoField` | PK, Auto | No | Unique vehicle identifier. |
| **customer_id** | `BigInt (FK)` | Indexed | No | Foreign key linking vehicle to its registered Customer owner. |
| **registration_number** | `CharField(30)` | Unique, Indexed | No | Unique license plate number (e.g. DHK-METRO-GA-11-2233). |
| **brand** | `CharField(100)` | Indexed | No | Vehicle manufacturer (e.g. Toyota, Honda, Mercedes-Benz). |
| **model_name** | `CharField(100)` | Indexed | No | Model name (e.g. Camry, Civic, Corolla Cross). |
| **manufacture_year** | `PositiveIntegerField` | None | Yes | Year of vehicle manufacture (e.g. 2021). |
| **engine_number** | `CharField(100)` | None | Yes | Engine block serial number. |
| **chassis_number** | `CharField(100)` | None | Yes | 17-digit Vehicle Identification Number (VIN). |
| **color** | `CharField(50)` | None | Yes | Exterior paint finish color. |
| **fuel_type** | `CharField(20)` | Choices | No | Fuel type: petrol, diesel, hybrid, electric, octane, cng_lpg. |
| **notes** | `TextField` | None | Yes | Special physical remarks (pre-existing scratches, modifications). |

### Table: `appointments_appointment`
**Description:** Manages future scheduled workshop visits, check-in statuses, and technician allocations.

| Field Name | Data Type | Constraints / Index | Null | Description & Rules |
| :--- | :--- | :--- | :--- | :--- |
| **id** | `BigAutoField` | PK, Auto | No | Unique appointment identifier. |
| **appointment_number** | `CharField(30)` | Unique, Indexed | No | Formatted booking code (e.g. APT-20260820-001). |
| **customer_id** | `BigInt (FK)` | Indexed | No | Foreign key to the Customer booking the appointment. |
| **vehicle_id** | `BigInt (FK)` | Indexed | No | Foreign key to the Vehicle to be serviced. |
| **assigned_mechanic_id** | `BigInt (FK)` | Nullable | Yes | Foreign key to accounts_user (role=mechanic) pre-assigned. |
| **appointment_date** | `DateField` | Indexed | No | Target date of workshop arrival. |
| **appointment_time** | `TimeField` | None | Yes | Target time slot of arrival. |
| **status** | `CharField(20)` | Choices | No | Status: scheduled, confirmed, checked_in, completed, cancelled. |
| **reason** | `CharField(255)` | None | No | Brief summary of requested maintenance/repair. |
| **notes** | `TextField` | None | Yes | Internal service advisor coordination notes. |
| **created_by_id** | `BigInt (FK)` | Nullable | Yes | Staff user who logged the appointment. |
| **created_at** | `DateTimeField` | Auto Now Add | No | Booking creation timestamp. |

### Table: `services_service`
**Description:** Standard catalog of billable workshop labor operations and baseline service fees.

| Field Name | Data Type | Constraints / Index | Null | Description & Rules |
| :--- | :--- | :--- | :--- | :--- |
| **id** | `BigAutoField` | PK, Auto | No | Unique service identifier. |
| **code** | `CharField(20)` | Unique, Indexed | No | Standardized service SKU code (e.g. SRV-OIL-01). |
| **name** | `CharField(100)` | Indexed | No | Descriptive service title (e.g. Full Synthetic Engine Oil Flush). |
| **description** | `TextField` | None | Yes | Comprehensive scope of labor operations included. |
| **standard_price** | `DecimalField(10,2)` | None | No | Baseline retail labor charge. |
| **is_active** | `BooleanField` | Default: True | No | Whether service is available for job card selection. |

### Table: `jobcards_jobcard`
**Description:** Primary operational work order binding customer, vehicle, mechanic, inspection, and lifecycle state.

| Field Name | Data Type | Constraints / Index | Null | Description & Rules |
| :--- | :--- | :--- | :--- | :--- |
| **id** | `BigAutoField` | PK, Auto | No | Unique job card primary key. |
| **job_number** | `CharField(30)` | Unique, Indexed | No | Formatted identifier (e.g. JOB-202608-0042). |
| **customer_id** | `BigInt (FK)` | Indexed | No | Foreign key to Customer. |
| **vehicle_id** | `BigInt (FK)` | Indexed | No | Foreign key to Vehicle (validated to match Customer). |
| **assigned_mechanic_id** | `BigInt (FK)` | Indexed | Yes | Foreign key to User (role=mechanic) responsible for work. |
| **bay_number** | `CharField(20)` | Choices | No | Allocated service bay (e.g. bay_1, lift_a, wash_bay). |
| **status** | `CharField(20)` | Choices, Indexed | No | pending, in_progress, waiting_parts, completed, delivered, cancelled. |
| **complaint** | `TextField` | None | No | Customer stated issues and symptoms. |
| **diagnosis** | `TextField` | None | Yes | Technician diagnostic root cause analysis. |
| **work_notes** | `TextField` | None | Yes | Execution logs and repair steps performed. |
| **labor_hours** | `DecimalField(5,2)` | Default: 0.00 | No | Total actual billable technician labor hours. |
| **estimated_cost** | `DecimalField(10,2)` | Default: 0.00 | No | Preliminary ballpark estimate given at intake. |
| **estimated_delivery** | `DateField` | None | Yes | Target completion date for vehicle pickup. |
| **created_by_id** | `BigInt (FK)` | Nullable | Yes | Staff user who created the job card. |
| **created_at** | `DateTimeField` | Auto Now Add | No | Intake timestamp. |
| **updated_at** | `DateTimeField` | Auto Now | No | Last mutation timestamp. |

### Table: `jobcards_jobcardstatuslog`
**Description:** Immutable audit trail capturing every state transition in the job card lifecycle.

| Field Name | Data Type | Constraints / Index | Null | Description & Rules |
| :--- | :--- | :--- | :--- | :--- |
| **id** | `BigAutoField` | PK, Auto | No | Unique log entry identifier. |
| **job_card_id** | `BigInt (FK)` | Indexed | No | Foreign key to the JobCard. |
| **old_status** | `CharField(20)` | None | No | Previous state (e.g. pending). |
| **new_status** | `CharField(20)` | None | No | New state (e.g. in_progress). |
| **note** | `TextField` | None | Yes | Reason or explanation for status change. |
| **changed_by_id** | `BigInt (FK)` | Nullable | Yes | User who executed the transition. |
| **created_at** | `DateTimeField` | Auto Now Add | No | Exact timestamp of transition. |

### Table: `jobcards_inspection`
**Description:** Multi-point vehicle technical health audit linked 1-to-1 with JobCard.

| Field Name | Data Type | Constraints / Index | Null | Description & Rules |
| :--- | :--- | :--- | :--- | :--- |
| **id** | `BigAutoField` | PK, Auto | No | Unique inspection identifier. |
| **job_card_id** | `BigInt (OneToOne)` | Unique, Indexed | No | 1-to-1 relationship with parent JobCard. |
| **inspection_date** | `DateField` | None | No | Date inspection was performed. |
| **odometer** | `PositiveIntegerField` | None | No | Vehicle odometer mileage reading in km/miles. |
| **engine_oil** | `CharField(20)` | Choices | No | good, warning, critical. |
| **coolant** | `CharField(20)` | Choices | No | good, warning, critical. |
| **brake_fluid** | `CharField(20)` | Choices | No | good, warning, critical. |
| **battery** | `CharField(20)` | Choices | No | good, warning, critical. |
| **brakes** | `CharField(20)` | Choices | No | good, warning, critical. |
| **tires** | `CharField(20)` | Choices | No | good, warning, critical. |
| **lights** | `CharField(20)` | Choices | No | good, warning, critical. |
| **suspension** | `CharField(20)` | Choices | No | good, warning, critical. |
| **steering** | `CharField(20)` | Choices | No | good, warning, critical. |
| **air_filter** | `CharField(20)` | Choices | No | good, warning, critical. |
| **transmission** | `CharField(20)` | Choices | No | good, warning, critical. |
| **exterior** | `CharField(20)` | Choices | No | good, warning, critical. |
| **interior** | `CharField(20)` | Choices | No | good, warning, critical. |
| **general_summary** | `TextField` | None | Yes | Summary of vehicle roadworthiness. |
| **mechanic_notes** | `TextField` | None | Yes | Technical technician notes. |
| **inspection_photo** | `ImageField` | Nullable | Yes | Photo attachment of damage/defects. |

### Table: `billing_estimate`
**Description:** Itemized pre-repair cost quotation requiring customer digital approval before work execution.

| Field Name | Data Type | Constraints / Index | Null | Description & Rules |
| :--- | :--- | :--- | :--- | :--- |
| **id** | `BigAutoField` | PK, Auto | No | Unique estimate identifier. |
| **estimate_number** | `CharField(30)` | Unique, Indexed | No | Formatted quote code (e.g. EST-202608-0019). |
| **customer_id** | `BigInt (FK)` | Indexed | No | Foreign key to Customer. |
| **vehicle_id** | `BigInt (FK)` | Indexed | No | Foreign key to Vehicle. |
| **job_card_id** | `BigInt (FK)` | Nullable, Indexed | Yes | Foreign key to associated JobCard. |
| **parts_amount** | `DecimalField(10,2)` | Default: 0.00 | No | Subtotal of spare parts costs. |
| **labor_amount** | `DecimalField(10,2)` | Default: 0.00 | No | Subtotal of labor charges. |
| **discount_amount** | `DecimalField(10,2)` | Default: 0.00 | No | Promotional or goodwill discount. |
| **tax_amount** | `DecimalField(10,2)` | Default: 0.00 | No | Calculated VAT/tax amount. |
| **total_amount** | `DecimalField(10,2)` | Default: 0.00 | No | Grand total quoted amount. |
| **status** | `CharField(20)` | Choices | No | draft, sent, approved, rejected, expired. |
| **notes** | `TextField` | None | Yes | Terms, exclusions, and warranty disclaimers. |
| **validity_date** | `DateField` | None | Yes | Quote price expiration date. |
| **approved_at** | `DateTimeField` | Nullable | Yes | Timestamp when customer digitally approved. |

### Table: `inventory_part`
**Description:** Spare parts catalog, physical stock levels, minimum safety thresholds, and unit costs.

| Field Name | Data Type | Constraints / Index | Null | Description & Rules |
| :--- | :--- | :--- | :--- | :--- |
| **id** | `BigAutoField` | PK, Auto | No | Unique spare part SKU identifier. |
| **part_number** | `CharField(50)` | Unique, Indexed | No | Manufacturer OEM SKU (e.g. TOY-04152-YZZA1). |
| **name** | `CharField(100)` | Indexed | No | Descriptive part name (e.g. Engine Oil Filter). |
| **description** | `TextField` | None | Yes | Compatibility, vehicle fitment, and dimensions. |
| **quantity_on_hand** | `PositiveIntegerField` | Default: 0 | No | Physical warehouse stock count (atomic updates). |
| **reorder_level** | `PositiveIntegerField` | Default: 5 | No | Low-stock trigger threshold. |
| **unit_cost** | `DecimalField(10,2)` | Default: 0.00 | No | Procurement / purchase cost per unit. |
| **is_active** | `BooleanField` | Default: True | No | Whether part is active for requisition. |

### Table: `inventory_stockmovement`
**Description:** Immutable ledger tracking additions (in), job disbursements (out), and audit adjustments.

| Field Name | Data Type | Constraints / Index | Null | Description & Rules |
| :--- | :--- | :--- | :--- | :--- |
| **id** | `BigAutoField` | PK, Auto | No | Unique stock transaction identifier. |
| **part_id** | `BigInt (FK)` | Indexed | No | Foreign key to Part SKU. |
| **movement_type** | `CharField(20)` | Choices | No | in (Supplier Delivery), out (Job Usage), adjustment (Audit). |
| **quantity** | `PositiveIntegerField` | None | No | Number of units moved. |
| **reference** | `CharField(100)` | None | Yes | Supporting ID (e.g. Supplier PO #8812 or JOB-0042). |
| **notes** | `TextField` | None | Yes | Explanation of stock movement. |
| **recorded_by_id** | `BigInt (FK)` | Nullable | Yes | User who executed the movement. |
| **created_at** | `DateTimeField` | Auto Now Add | No | Timestamp of stock mutation. |

### Table: `billing_invoice`
**Description:** Formal financial tax invoice generated from completed Job Card and collected payments.

| Field Name | Data Type | Constraints / Index | Null | Description & Rules |
| :--- | :--- | :--- | :--- | :--- |
| **id** | `BigAutoField` | PK, Auto | No | Unique invoice identifier. |
| **invoice_number** | `CharField(30)` | Unique, Indexed | No | Sequential tax invoice code (e.g. INV-202608-0115). |
| **job_card_id** | `BigInt (OneToOne)` | Unique, Indexed | No | 1-to-1 relationship with completed JobCard. |
| **subtotal** | `DecimalField(10,2)` | Default: 0.00 | No | Net amount before taxes and discounts. |
| **tax_amount** | `DecimalField(10,2)` | Default: 0.00 | No | Calculated VAT/Sales tax. |
| **total_amount** | `DecimalField(10,2)` | Default: 0.00 | No | Final gross payable amount. |
| **status** | `CharField(20)` | Choices | No | draft, issued, paid, void. |
| **payment_method** | `CharField(20)` | Choices | Yes | cash, credit_card, debit_card, bank_transfer, mobile_money. |
| **payment_reference** | `CharField(100)` | None | Yes | Transaction slip ID, check #, or mobile money TRX ID. |
| **notes** | `TextField` | None | Yes | Payment terms and warranty conditions. |
| **issued_at** | `DateTimeField` | Nullable | Yes | Timestamp when invoice was finalized. |
| **paid_at** | `DateTimeField` | Nullable | Yes | Timestamp when full payment was received. |

### Table: `billing_invoiceline`
**Description:** Itemized line items (services, spare parts, manual labor) attached to an Invoice.

| Field Name | Data Type | Constraints / Index | Null | Description & Rules |
| :--- | :--- | :--- | :--- | :--- |
| **id** | `BigAutoField` | PK, Auto | No | Unique line item identifier. |
| **invoice_id** | `BigInt (FK)` | Indexed | No | Foreign key to parent Invoice. |
| **line_type** | `CharField(20)` | Choices | No | service, part, manual. |
| **description** | `CharField(255)` | None | No | Item description displayed on customer receipt. |
| **quantity** | `PositiveIntegerField` | Default: 1 | No | Quantity billed. |
| **unit_price** | `DecimalField(10,2)` | None | No | Unit price per item. |
| **line_total** | `DecimalField(10,2)` | None | No | Calculated quantity * unit_price. |

### Table: `chatbot_knowledgedocument`
**Description:** Stores vectorized semantic chunks and metadata for RAG AI Assistant retrieval.

| Field Name | Data Type | Constraints / Index | Null | Description & Rules |
| :--- | :--- | :--- | :--- | :--- |
| **id** | `BigAutoField` | PK, Auto | No | Unique document embedding identifier. |
| **source_app** | `CharField(50)` | Indexed | No | Source Django app (jobcards, inventory, customers, vehicles). |
| **source_id** | `BigInt` | Indexed | No | Primary key ID in source model. |
| **title** | `CharField(255)` | None | No | Document header / title. |
| **content** | `TextField` | None | No | Textual representation of record state. |
| **embedding_vector** | `TextField / Vector` | None | Yes | Serialized vector embedding array. |
| **created_at** | `DateTimeField` | Auto Now Add | No | Embedding generation timestamp. |
| **updated_at** | `DateTimeField` | Auto Now | No | Last synchronization timestamp. |

### Table: `chatbot_chathistory`
**Description:** Audit history of natural language staff queries and AI Assistant responses.

| Field Name | Data Type | Constraints / Index | Null | Description & Rules |
| :--- | :--- | :--- | :--- | :--- |
| **id** | `BigAutoField` | PK, Auto | No | Unique chat record identifier. |
| **user_id** | `BigInt (FK)` | Indexed | No | Foreign key to accounts_user who asked the query. |
| **user_prompt** | `TextField` | None | No | Raw natural language question submitted by staff. |
| **assistant_response** | `TextField` | None | No | Generated LLM markdown response. |
| **retrieved_context** | `TextField` | None | Yes | Ground-truth context retrieved from database. |
| **created_at** | `DateTimeField` | Auto Now Add | No | Timestamp of interaction. |

---

# 5. System Features & Detailed Use Cases

## UC-01: User Authentication, Session Security & Role-Based Dashboard Routing
**Primary Actors:** All System Users (Staff and Customers)  
**Business Trigger:** User navigates to login portal and submits authentication credentials.  
**Preconditions:** User account exists and is marked 'is_active = True' in database.  
**Post-Condition:** Secure session created; user redirected to role-appropriate workspace dashboard.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | User enters username/email and password on the login screen. | System validates input format and enforces rate-limiting throttle checks. |
| **2** | User clicks [Sign In]. | System securely hashes input password and matches against stored PBKDF2-SHA256 hash in User table. |
| **3** | System establishes authenticated session with secure HTTP-only cookie. | System inspects the user's role field (admin, manager, receptionist, mechanic, customer). |
| **4** | System evaluates role permission matrix. | System redirects user to their dedicated role-tailored dashboard (e.g. Mechanic Workbench, Customer Portal, Reception Desk). |

**Alternate Flows:**
AF-01: Invalid password entered -> System displays generic error 'Invalid credentials' and increments failed attempt counter.
AF-02: Account deactivated (is_active=False) -> System blocks login with message 'Your account is suspended. Contact Administrator.'
AF-03: User role is 'customer' -> System verifies linked Customer profile before loading portal.

**Exceptions:**
EF-01: Session timeout -> System automatically invalidates session after 30 minutes of inactivity and prompts re-login.

**Business Rules:**
BR-01: Passwords must be at least 8 characters with alphanumeric and special characters.
BR-02: 5 consecutive failed logins trigger a 15-minute temporary IP lockout.
BR-03: Plaintext passwords are never stored or logged.

---

## UC-02: Customer Profile Lifecycle & Historical Fleet Management
**Primary Actors:** Receptionist, Workshop Manager, Administrator  
**Business Trigger:** A new customer engages the workshop or an existing client requests contact updates.  
**Preconditions:** Staff user is authenticated with receptionist, manager, or admin permissions.  
**Post-Condition:** Customer profile is persisted with unique primary key; ready for vehicle associations.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | User accesses Customer Management directory (/customers/) and clicks [Add New Customer]. | System renders CustomerForm with full_name, phone_number, email, and address fields. |
| **2** | User inputs client details and submits. | System validates phone number format and email uniqueness. |
| **3** | System persists Customer record. | System creates customer profile, initializes empty vehicle list, and displays Customer Detail view with complete historical service timeline. |

**Alternate Flows:**
AF-01: Customer already exists with matching phone number -> System prompts 'Customer with this phone number exists' and offers link to view existing profile.
AF-02: Customer updates residential address -> System updates record and reflects change on all future invoices.

**Exceptions:**
EF-01: Database connection failure -> System rolls back transaction and displays user-friendly error.

**Business Rules:**
BR-04: Customer phone number must be unique across active accounts.
BR-05: Deleting a customer is soft-restricted if active job cards or unpaid invoices exist.

---

## UC-03: Vehicle Registration, VIN Decoding & Profile Management
**Primary Actors:** Receptionist, Workshop Manager  
**Business Trigger:** A customer registers a newly purchased or serviced vehicle at the workshop.  
**Preconditions:** Customer profile already exists in the system.  
**Post-Condition:** Vehicle record created and permanently linked to customer; ready for appointment booking and job card dispatch.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | User clicks [Add Vehicle] on Customer Detail page or navigates to /vehicles/create/. | System displays VehicleForm with customer FK, plate number, brand, model, year, VIN, engine number, color, fuel type, and notes. |
| **2** | User enters vehicle registration plate number (e.g. 'DHK-METRO-GA-11-2233') and 17-character VIN. | System checks registration number uniqueness across the entire vehicle database. |
| **3** | User selects fuel type (Petrol, Diesel, Hybrid, Electric, CNG/LPG) and inputs engine serial. | System validates manufacture year (1950 <= year <= Current Year + 1). |
| **4** | User submits the form. | System saves Vehicle record linked to Customer and redirects to Vehicle Overview timeline. |

**Alternate Flows:**
AF-01: Registration number already registered to another customer -> System displays 'Vehicle with this registration number is already registered' and requires manager override.
AF-02: VIN format is incomplete -> System flags warning but allows manual continuation if historic vehicle.

**Exceptions:**
EF-01: Orphaned vehicle entry attempt -> Prevented by non-null foreign key constraint to Customer.

**Business Rules:**
BR-06: Vehicle registration number must be unique across all active database records.
BR-07: Vehicle must belong to exactly one customer at any given point in time.

---

## UC-04: Service Appointment Booking & Dynamic Calendar Scheduling
**Primary Actors:** Customer (via Portal), Receptionist, Service Advisor  
**Business Trigger:** Customer requests scheduled maintenance via web portal or calls service desk.  
**Preconditions:** Customer and Vehicle records exist; user authenticated.  
**Post-Condition:** Appointment created in 'scheduled' state; visible on front-desk appointment calendar and customer portal.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | User opens Appointment booking form (/appointments/create/). | System renders appointment datepicker, time slot selector, reason textarea, and vehicle dropdown. |
| **2** | User selects Customer, Vehicle, desired service date/time, and describes reason for visit. | System validates that the requested time slot is during operational hours and has open workshop capacity. |
| **3** | Receptionist optionally assigns a preferred mechanic and service bay. | System computes appointment conflict matrix across all active technicians. |
| **4** | User clicks [Confirm Appointment]. | System generates unique appointment_number (e.g. APT-20260820-0042), sets status to 'scheduled', and logs booking timestamp. |

**Alternate Flows:**
AF-01: Requested time slot is fully booked -> System suggests alternative available time slots on the same date.
AF-02: Customer cancels appointment online -> System prompts for reason, updates status to 'cancelled', and frees workshop capacity.

**Exceptions:**
EF-01: Booking in past date -> System raises validation error 'Appointment date cannot be in the past.'

**Business Rules:**
BR-08: Appointments must be booked at least 2 hours in advance.
BR-09: A vehicle cannot have two simultaneous non-cancelled appointments.

---

## UC-05: Express Vehicle Intake & Workshop Bay Reception Check-In
**Primary Actors:** Receptionist, Service Advisor  
**Business Trigger:** Vehicle physically arrives at the workshop intake gate.  
**Preconditions:** Vehicle is present on workshop premises; Receptionist is logged in.  
**Post-Condition:** Vehicle checked into workshop floor; draft Job Card initialized in 'pending' status.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | Receptionist opens Express Intake form (/accounts/express-intake/) or locates scheduled Appointment in Today's Queue. | System displays unified fast-track check-in screen. |
| **2** | Receptionist enters or verifies customer phone number, vehicle plate, current complaint, and assigns service bay. | System checks if customer/vehicle exists; if not, automatically instantiates them in one atomic transaction. |
| **3** | Receptionist selects assigned mechanic and clicks [Check-In & Create Job Card]. | System updates Appointment status to 'checked_in', generates sequential JobCard (JOB-YYYYMM-XXXX), and initializes JobCardStatusLog. |
| **4** | System prints thermal vehicle intake tag. | Tag contains Job Number, QR code, Customer Name, and Bay Number to attach to vehicle windshield. |

**Alternate Flows:**
AF-01: Vehicle is walk-in without prior appointment -> System executes inline creation of Customer, Vehicle, and JobCard simultaneously.
AF-02: Bay is currently occupied -> System permits assignment to 'Unassigned' or 'Fast Service Bay'.

**Exceptions:**
EF-01: Barcode scanner read failure -> Receptionist manually types registration number.

**Business Rules:**
BR-10: Intake timestamp is permanently recorded in UTC and displayed in Asia/Dhaka local timezone.
BR-11: Intake cannot proceed without capturing at least one initial complaint description.

---

## UC-06: Job Card Creation, Service Selection & Technician Allocation
**Primary Actors:** Workshop Floor Manager, Receptionist  
**Business Trigger:** Vehicle intake completed and repair plan needs formalization.  
**Preconditions:** Vehicle checked in; staff user has manager/receptionist permissions.  
**Post-Condition:** Job Card persisted in 'pending' state; visible on Mechanic workbench and Manager overview.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | User opens Job Card Form (/jobcards/create/) and selects Customer. | System dynamically filters Vehicle dropdown to only display vehicles owned by that customer via AJAX. |
| **2** | User selects Vehicle, assigns Certified Mechanic, selects Bay Number, and checks required catalog Services. | System calculates cumulative baseline labor charges and estimated completion delivery date. |
| **3** | User enters detailed Customer Complaint, preliminary Technical Diagnosis, and initial Estimated Cost. | System validates that estimated delivery date is >= current date. |
| **4** | User submits the Job Card. | System assigns unique sequence job_number (e.g. JOB-202608-0112), sets status to 'pending', writes initial audit row in JobCardStatusLog, and pushes notification to Mechanic Workbench. |

**Alternate Flows:**
AF-01: Customer requests custom service not in catalog -> User inputs manual service description and custom price in estimate phase.
AF-02: Vehicle selected does not match Customer -> System raises form validation error blocking submission.

**Exceptions:**
EF-01: Mechanic is on leave or overloaded -> Manager receives workload alert badge but can override assignment.

**Business Rules:**
BR-12: Job Card numbers are strictly sequential per year/month and cannot be reused.
BR-13: Status changes must always record the user_id, timestamp, and optional status change note.

---

## UC-07: Digital Multi-Point Vehicle Technical Inspection & Diagnostic Audit
**Primary Actors:** Assigned Mechanic / Technician  
**Business Trigger:** Mechanic receives assigned Job Card and begins physical vehicle diagnosis.  
**Preconditions:** Job Card is assigned to authenticated mechanic and is in 'pending' or 'in_progress' state.  
**Post-Condition:** Inspection permanently stored; attached to Job Card for manager quotation assembly and customer viewing.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | Mechanic logs into tablet workbench (/jobcards/inspections/) and clicks [Start Inspection] on assigned Job Card. | System loads multi-point InspectionForm with 15 diagnostic inspection categories. |
| **2** | Mechanic inputs current odometer mileage reading. | System checks mileage against historical vehicle readings to verify it is >= last recorded value. |
| **3** | Mechanic inspects and grades each component as Good (Green), Warning (Yellow), or Critical (Red): Engine Oil, Coolant, Brake Fluid, Battery, Brakes, Tires, Lights, Suspension, Steering, Air Filter, Transmission, Exterior, Interior. | System dynamically updates interactive visual vehicle health score indicator. |
| **4** | Mechanic inputs detailed technical notes, general summary, and optionally uploads a photo of worn/damaged components. | System processes and validates image upload (JPG/PNG <= 5MB). |
| **5** | Mechanic clicks [Submit Inspection]. | System creates/updates 1-to-1 Inspection model linked to Job Card, transitions Job Card status to 'in_progress', and triggers estimate generation alert. |

**Alternate Flows:**
AF-01: Critical safety defect discovered (e.g. Brake pad < 1mm) -> System flags Job Card with high-priority 'SAFETY WARNING' badge.
AF-02: Mechanic needs to amend inspection later -> Allowed while Job Card remains in 'in_progress' state.

**Exceptions:**
EF-01: Odometer entered is lower than previous record -> System prompts warning 'Odometer reading appears lower than previous record. Please verify.'

**Business Rules:**
BR-14: All 13 core inspection categories must be graded before submitting final inspection.
BR-15: Inspection photos are stored with secure randomized UUID filenames.

---

## UC-08: Itemized Cost Estimation, Quotation Assembly & Customer Digital Approval
**Primary Actors:** Workshop Manager, Customer (Vehicle Owner)  
**Business Trigger:** Technical inspection completed; cost breakdown must be authorized before proceeding with expensive repairs.  
**Preconditions:** Job Card has linked Inspection; catalog services and parts prices are defined.  
**Post-Condition:** Estimate is approved; Job Card workflow is formally authorized for parts and labor expenditure.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | Workshop Manager opens Estimate creation view (/billing/estimates/create/) referencing the Job Card. | System pre-fills customer, vehicle, and inspection diagnosis. |
| **2** | Manager selects required spare parts, specifies labor amounts, enters discount amount, and sets tax rate. | System computes parts_amount, labor_amount, discount_amount, tax_amount, and grand total_amount. |
| **3** | Manager sets validity date (e.g. valid for 14 days) and changes status to 'Sent'. | System generates estimate_number (EST-YYYYMM-XXXX), locks line items, and dispatches notification to Customer Portal. |
| **4** | Customer logs into Customer Portal, reviews itemized parts and labor breakdown, and clicks [Approve Estimate]. | System prompts digital confirmation, records approval timestamp, transitions Estimate status to 'approved', and unlocks full parts requisition for mechanic. |

**Alternate Flows:**
AF-01: Customer rejects estimate with note (e.g. 'Decline transmission flush for now') -> Status changes to 'rejected'; Manager revises line items and re-issues Estimate v2.
AF-02: Verbal phone approval given -> Manager selects [Manual Staff Approval Override] and logs 'Approved verbally via phone by owner'.

**Exceptions:**
EF-01: Estimate expires past validity date -> System marks Estimate as 'expired' requiring manager re-validation.

**Business Rules:**
BR-16: Mechanics cannot withdraw spare parts exceeding $100 without an Approved Estimate or Manager override.
BR-17: Approved estimates cannot have line items deleted; only amended via supplementary estimates.

---

## UC-09: Floor Repair Execution, Diagnostic Work Logging & Labor Hour Recording
**Primary Actors:** Assigned Mechanic / Technician  
**Business Trigger:** Estimate is approved and mechanic performs physical mechanical repairs.  
**Preconditions:** Job Card is in 'in_progress' state and assigned to logged-in mechanic.  
**Post-Condition:** Work notes and labor hours are recorded in Job Card; audit logs updated.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | Mechanic opens MechanicJobCardUpdateForm on tablet workbench. | System displays work notes textarea, diagnosis notes, and labor hours input. |
| **2** | Mechanic performs physical repairs (e.g. replaces brake discs, flushes fluids, recalibrates alignment). | Mechanic enters real-time execution notes describing tasks performed. |
| **3** | Mechanic logs actual billable labor hours spent (e.g. 3.5 hours). | System validates that labor hours is a positive decimal number. |
| **4** | Mechanic saves update. | System persists work notes and updates Job Card record without modifying financial or invoice fields. |

**Alternate Flows:**
AF-01: Unforeseen mechanical complication discovered -> Mechanic appends notes to diagnosis and changes status to 'waiting_parts' or alerts Manager.
AF-02: Secondary mechanic assists on job -> Primary mechanic notes assistant contribution in work notes.

**Exceptions:**
EF-01: Unauthorized mechanic attempts edit -> System view decorator blocks access with HTTP 403 Forbidden.

**Business Rules:**
BR-18: Mechanics can only edit work_notes, diagnosis, and labor_hours; customer details and billing rates are read-only to mechanics.

---

## UC-10: Spare Part Requisition & Atomic Stock Movement Consumption
**Primary Actors:** Mechanic, Storekeeper / Inventory Manager  
**Business Trigger:** Mechanic requires physical replacement components from parts warehouse.  
**Preconditions:** Job Card is in 'in_progress' state; parts exist in inventory catalog.  
**Post-Condition:** Part quantity decremented atomically; stock movement ledger row permanently recorded.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | Mechanic or Storekeeper opens Stock Movement Form (/inventory/movements/create/). | System displays Part selector, Movement Type (In/Out/Adjustment), Quantity, Reference, and Notes. |
| **2** | User selects Part (e.g. 'Brake Pad Set - Front'), sets Type to 'Out', enters Quantity (e.g. 2), and references Job Number (e.g. 'JOB-202608-0112'). | System checks available quantity_on_hand for the selected SKU. |
| **3** | User submits stock requisition. | System opens an atomic database transaction (@transaction.atomic), writes StockMovement record, and decrements stock using F('quantity_on_hand') - quantity. |
| **4** | System evaluates updated quantity against reorder_level. | If quantity_on_hand <= reorder_level, system automatically triggers low-stock warning flag in inventory dashboard. |

**Alternate Flows:**
AF-01: Requested quantity exceeds available stock on hand -> System blocks transaction with error 'Insufficient stock on hand (Available: 1, Requested: 2)'.
AF-02: Part is marked inactive -> System blocks selection with error 'This part is archived/inactive.'

**Exceptions:**
EF-01: Concurrent stock withdrawal race condition -> Handled gracefully by PostgreSQL atomic F() expression preventing negative stock.

**Business Rules:**
BR-19: Stock deductions must always be executed using atomic database expressions.
BR-20: Requisition reference field must contain a valid Job Number or PO identifier.

---

## UC-11: Inventory Stock Replenishment, Safety Thresholds & Batch Adjustments
**Primary Actors:** Inventory Manager / Storekeeper, Administrator  
**Business Trigger:** Supplier delivery arrives at warehouse or annual physical stock audit is conducted.  
**Preconditions:** User has inventory management or admin privileges.  
**Post-Condition:** Inventory balance updated; audit log created; valuation metrics updated.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | Storekeeper opens Part catalog (/inventory/) or Stock Movement entry view. | System displays current SKU levels, reorder alerts, unit costs, and stock valuation summary. |
| **2** | Storekeeper enters incoming shipment details: Part SKU, Type 'In', Quantity (+50), Unit Cost ($45.00), Supplier Invoice Number reference. | System validates input values. |
| **3** | Storekeeper submits form. | System executes atomic update Part.objects.filter(id=...).update(quantity_on_hand=F('quantity_on_hand') + 50, unit_cost=45.00) and writes StockMovement log. |
| **4** | System recalculates warehouse inventory asset valuation. | System updates total asset valuation in executive dashboard and clears low-stock alerts. |

**Alternate Flows:**
AF-01: Physical audit reveals missing or broken items -> Storekeeper selects Type 'Adjustment', inputs negative quantity (-2), and logs reason 'Damaged during storage'.
AF-02: New Part SKU creation -> Storekeeper fills PartForm with part_number, name, description, reorder_level, unit_cost, and initial quantity.

**Exceptions:**
EF-01: Duplicate part_number SKU -> System raises unique constraint error 'Part number must be unique.'

**Business Rules:**
BR-21: Part numbers must be unique alphanumeric strings.
BR-22: Unit cost must be greater than zero.

---

## UC-12: Job Card Completion, Quality Inspection & Customer Handover
**Primary Actors:** Mechanic, Workshop Floor Manager  
**Business Trigger:** Mechanic completes physical repairs and vehicle passes final road test.  
**Preconditions:** Job Card is in 'in_progress' state; all inspection checklist items resolved.  
**Post-Condition:** Job Card marked 'completed'; billing queue notified; customer alerted.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | Mechanic completes work notes and clicks [Mark Work Completed]. | System validates that labor hours are entered and moves Job Card status to 'completed'. |
| **2** | Workshop Manager performs quality control inspection (cleanliness, road test, torque check). | Manager opens Job Card and verifies all requested complaints have diagnostic resolution notes. |
| **3** | Manager confirms quality sign-off. | System logs 'completed' in JobCardStatusLog and generates automated invoice preparation trigger for front desk. |
| **4** | System dispatches SMS/Email notification to Customer: 'Your vehicle is ready for pickup!' | Customer Portal status changes to 'Ready for Pickup'. |

**Alternate Flows:**
AF-01: Quality check fails -> Manager changes status back to 'in_progress' with note 'Rattle still present at 40mph - re-check sway bar links.'

**Exceptions:**
EF-01: Pending parts still unresolved -> System blocks completion until all parts lines are cleared.

**Business Rules:**
BR-23: A Job Card cannot be marked completed if labor hours is 0.00.
BR-24: Status log entries are append-only and cannot be updated or purged.

---

## UC-13: Tax Invoice Generation, Line Item Aggregation & Multi-Method Payment
**Primary Actors:** Receptionist, Workshop Manager, Finance Officer  
**Business Trigger:** Customer arrives to collect completed vehicle and settle account.  
**Preconditions:** Job Card is in 'completed' status; invoice not yet issued.  
**Post-Condition:** Invoice is marked 'paid'; Job Card is marked 'delivered'; revenue ledger updated.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | Receptionist opens completed Job Card and clicks [Generate Final Invoice]. | System instantiates Invoice record, populates InvoiceLine rows from catalog services, consumed parts, and labor fees. |
| **2** | System computes Subtotal, applies standard VAT/Tax rate (e.g. 15%), applies any approved discount, and calculates Total Amount. | System renders editable InvoiceForm for review. |
| **3** | Receptionist verifies items and clicks [Issue Invoice]. | System generates official invoice_number (INV-YYYYMM-XXXX), marks status as 'issued', and records issued_at timestamp. |
| **4** | Customer pays balance. Receptionist enters payment details via RecordPaymentForm (Amount, Method: Cash/Card/Mobile, Reference). | System validates payment amount >= invoice total, sets status to 'paid', logs paid_at timestamp, and transitions Job Card status to 'delivered'. |
| **5** | Receptionist clicks [Print Invoice]. | System renders official print-ready A4 tax invoice with corporate header, itemized breakdown, tax registration number, and warranty disclaimers. |

**Alternate Flows:**
AF-01: Partial payment received -> System records payment and keeps invoice in 'issued' status with remaining balance due.
AF-02: Billing dispute or error -> Manager voids invoice with documented rationale and issues corrected invoice.

**Exceptions:**
EF-01: Attempting to modify a paid invoice -> System blocks edit; paid invoices are strictly immutable.

**Business Rules:**
BR-25: Paid invoices cannot be deleted, modified, or re-opened.
BR-26: Job Card cannot transition to 'delivered' without full invoice settlement or authorized credit term.

---

## UC-14: AI RAG Assistant Operational Querying & Document Embedding Synchronization
**Primary Actors:** All Staff Users (Managers, Technicians, Receptionists)  
**Business Trigger:** Staff user types a natural language inquiry into the embedded AI Assistant chat drawer.  
**Preconditions:** User authenticated; database sync signals active; API key configured.  
**Post-Condition:** Query answered accurately with zero hallucination; interaction logged in chat audit history.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | User opens Chat Assistant sidebar (/chatbot/) and inputs query: 'What parts were replaced on vehicle DHK-METRO-GA-11-2233 in the last 6 months?' | JavaScript client asynchronously POSTs prompt payload to /chatbot/api/query/. |
| **2** | RAG engine analyzes query intent and performs semantic vector similarity search against KnowledgeDocument embeddings table. | System retrieves top matching context records (JobCards, Vehicles, StockMovements, Services). |
| **3** | RAG pipeline constructs ground-truth prompt containing factual database context and system constraints. | System queries LLM gateway (OpenRouter/OpenAI API). |
| **4** | LLM generates grounded, factual markdown response citing specific dates, part numbers, and technicians. | Response is rendered in real-time chat stream and logged in ChatHistory. |

**Alternate Flows:**
AF-01: External LLM API is unreachable or times out (>5s) -> System falls back gracefully to local text-match SQL retrieval and returns raw data summary.
AF-02: New Job Card or Customer created -> Django signals automatically trigger KnowledgeDocument re-indexing.

**Exceptions:**
EF-01: User asks prompt injection or out-of-domain query -> System prompt guardrails enforce workshop domain boundaries.

**Business Rules:**
BR-27: AI Assistant must strictly adhere to database ground truth context.
BR-28: Knowledge base vectors must synchronize within 5 seconds of database record mutation.

---

## UC-15: Customer Portal Self-Service, Repair Progress Tracking & Document Hub
**Primary Actors:** Authenticated Customer (Vehicle Owner)  
**Business Trigger:** Vehicle owner logs into customer portal from smartphone or computer.  
**Preconditions:** Customer account exists with linked portal_user record.  
**Post-Condition:** Customer gains transparent access to vehicle status without placing phone calls to workshop.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | Customer logs into /accounts/customer-dashboard/. | System displays owned vehicles, upcoming appointments, active repairs, and invoice history. |
| **2** | Customer selects active repair order. | System renders visual multi-stage progress stepper: Intake -> Inspection -> In Progress -> Quality Check -> Ready for Pickup. |
| **3** | Customer inspects inspection findings and itemized estimate. | Customer clicks [Approve] or [Reject] with optional notes. |
| **4** | Customer downloads PDF of historical paid invoices and inspection reports. | System compiles and streams printable PDF documents directly to browser. |

**Alternate Flows:**
AF-01: Customer requests new appointment booking -> System opens simplified customer appointment wizard.
AF-02: Customer updates profile details -> System updates linked Customer contact record.

**Exceptions:**
EF-01: Customer attempts to access another user's vehicle ID -> System ORM query filters restrict results strictly to request.user.customer_profile.

**Business Rules:**
BR-29: Customer portal users can only access records strictly owned by their linked customer profile.
BR-30: Online estimate approval constitutes legally binding digital authorization.

---

## UC-16: Executive Analytics, Revenue Forecasting & Automotive News Intelligence
**Primary Actors:** Workshop Managing Director, Workshop Manager  
**Business Trigger:** Executive opens analytics and reporting hub (/reports/).  
**Preconditions:** User has manager or admin privileges.  
**Post-Condition:** Executive gains complete visibility into financial health, operational bottlenecks, and industry trends.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | User navigates to Executive Reports dashboard. | System aggregates database metrics across JobCards, Invoices, StockMovements, and Appointments. |
| **2** | System computes key operational and financial KPIs: Monthly Gross Revenue, Net Margin, Average Repair Turnaround Time, Bay Utilization %, Inventory Turnover Rate, Customer Retention %. | System renders interactive Chart.js visualizations. |
| **3** | System evaluates technician performance metrics (Jobs completed per mechanic, billable labor efficiency). | System displays mechanic leaderboard table. |
| **4** | System connects to Google News Automotive RSS feed. | System parses, filters, and renders cached automotive industry news bulletins (15-minute LocMemCache TTL). |

**Alternate Flows:**
AF-01: User selects custom date range filter (e.g. Last Quarter) -> System dynamically re-calculates all KPI cards and charts.
AF-02: User clicks [Export Report] -> System generates formatted Excel/CSV spreadsheet export.

**Exceptions:**
EF-01: RSS feed external network timeout -> System serves previously cached news articles without breaking page load.

**Business Rules:**
BR-31: Revenue calculations must reconcile 100% with paid invoice records.
BR-32: Reports dashboard queries must utilize database aggregation (Sum, Avg, Count) to avoid in-memory loops.

---

## UC-17: Audit Logging, Security Event Monitoring & User Access Control
**Primary Actors:** System Administrator, Compliance Officer  
**Business Trigger:** System detects suspicious authentication patterns or an administrative access review is initiated.  
**Preconditions:** User possesses Superuser (Admin) role; Django audit logging middleware is enabled.  
**Post-Condition:** Security event analyzed; unauthorized access mitigated; audit integrity preserved.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | Administrator accesses the System Audit Log Console (/admin/audit-logs/). | System renders chronological ledger of security events, failed login attempts, privilege escalations, and status mutations. |
| **2** | Administrator applies filters: Date Range, User Account, Severity Level (Info, Warning, Critical), Event Type. | System executes indexed database query and renders matching security log entries. |
| **3** | Administrator selects a flagged suspicious account (e.g. 10 failed logins from unusual IP) and clicks [Lock User Account]. | System sets is_active = False on accounts_user, immediately revokes all active session tokens, and logs the administrative lock action. |
| **4** | System transmits security alert to workshop management. | Management receives notification with incident summary and timestamp. |

**Alternate Flows:**
AF-01: User requests password reset -> Administrator triggers secure one-time password reset token via email.
AF-02: IP whitelist rule creation -> Administrator configures authorized workshop subnet IPs.

**Exceptions:**
EF-01: Tampering attempt on log table -> System database triggers reject UPDATE or DELETE operations on audit tables.

**Business Rules:**
BR-33: Audit logs must be append-only and cannot be altered by any user including administrators.
BR-34: Security logs must be archived for a minimum of 365 days.

---

## UC-18: Supplier Purchase Order Management & Parts Receiving Reconciliation
**Primary Actors:** Inventory Manager / Storekeeper, Finance Officer  
**Business Trigger:** Low stock warning thresholds are triggered or periodic replenishment orders are required.  
**Preconditions:** Part SKUs exist in catalog; user has inventory or management permissions.  
**Post-Condition:** Warehouse stock incremented accurately; vendor PO marked received; inventory valuation updated.  

#### Basic Execution Flow:
| Line | System Actor Action | System Automated Response |
| :---: | :--- | :--- |
| **1** | Storekeeper reviews Low Stock Alerts dashboard (/inventory/low-stock/) identifying parts where quantity <= reorder_level. | System lists low-stock SKUs with suggested procurement quantities. |
| **2** | Storekeeper creates Purchase Order specifying Vendor, Part SKUs, Quantities, and Expected Unit Cost. | System compiles PO draft, calculates total procurement commitment, and submits for Manager sign-off. |
| **3** | Vendor delivers physical shipment. Storekeeper inspects items and opens PO Receiving screen. | System displays expected quantities versus delivered quantities. |
| **4** | Storekeeper enters verified quantities (+50 units) and confirms intake. | System automatically generates StockMovement (Type: In) records, increments Part.quantity_on_hand via atomic F() expressions, updates unit_cost, and clears low-stock flags. |

**Alternate Flows:**
AF-01: Partial shipment delivered -> System receives available quantity, keeps PO in 'Partially Received' state, and awaits remainder.
AF-02: Damaged parts rejected at intake -> Storekeeper logs damaged count and dispatches return slip to supplier.

**Exceptions:**
EF-01: Cost discrepancy between PO and invoice -> System requires manager authorization before accepting updated unit cost.

**Business Rules:**
BR-35: Receiving transactions must reference a formal PO or Vendor Delivery Note number.
BR-36: Stock balances must update atomically to prevent race conditions with floor mechanics.

---

# 6. Other Non-Functional Requirements
### 6.1 Performance Requirements
- Page loads < 800 ms under 50 concurrent staff sessions.
- AI RAG query response < 2.5 seconds.
- Executive reports dashboard < 1.5 seconds across 10,000+ records.
### 6.2 Safety Requirements
- High-voltage EV battery and hoist hydraulic safety disclaimers printed on all inspection sheets.
### 6.3 Security Requirements
- Strict RBAC, CSRF token validation, PBKDF2 password hashing, SQL injection parameterized queries.
### 6.4 Quality Attributes
- Availability 99.9%, Transactional ACID reliability, Code modularity across 9 apps.

# 7. Operational, Maintenance & Legal Requirements
- PostgreSQL automated daily backups at 00:00 (RPO <= 24h, RTO <= 1h).
- Timezone standardized on `Asia/Dhaka` (UTC+6).

# Appendix A: Comprehensive Domain Glossary
| Term | Definition |
| :--- | :--- |
| **Job Card** | Primary operational work order capturing complaints, technician, checklist, parts, and labor fees. |
| **VIN / Chassis No.** | Unique 17-character alphanumeric Vehicle Identification Number. |
| **RAG Assistant** | Retrieval-Augmented Generation AI system querying live database vector embeddings. |
| **Stock Movement** | Immutable ledger entry recording addition (in), consumption (out), or adjustments of parts. |
| **Estimate** | Formal pre-repair cost quotation requiring customer approval before work execution. |
| **RBAC** | Role-Based Access Control restricting system capabilities across 5 distinct user roles. |

# Appendix D: Requirements Traceability Matrix
| Req ID | Requirement Description | Use Case | Test Case ID | Verification Method |
| :--- | :--- | :--- | :--- | :--- |
| **FR-01** | User authentication and PBKDF2 password hashing | UC-01 | `TC-AUTH-01` | Automated Security Test |
| **FR-02** | Role-based access control and dashboard redirect | UC-01 | `TC-AUTH-02` | Unit & Integration Test |
| **FR-03** | Customer profile creation and unique phone index | UC-02 | `TC-CUST-01` | Form Boundary Test |
| **FR-04** | Vehicle registration with 17-char VIN check | UC-03 | `TC-VEH-01` | Validation Test |
| **FR-05** | Online appointment booking with slot collision check | UC-04 | `TC-APT-01` | Functional Test |
| **FR-06** | Express vehicle intake and intake tag generation | UC-05 | `TC-INTK-01` | E2E Workflow Test |
| **FR-07** | Job card creation with sequential job number | UC-06 | `TC-JOB-01` | Integration Test |
| **FR-08** | Multi-point technical inspection with 15 categories | UC-07 | `TC-INSP-01` | UI & API Test |
| **FR-09** | Cost estimate generation with digital customer approval | UC-08 | `TC-EST-01` | Portal Approval Test |
| **FR-10** | Mechanic labor hour logging and work notes entry | UC-09 | `TC-TECH-01` | Workbench Test |
| **FR-11** | Atomic stock movement deduction with F() expression | UC-10 | `TC-INV-01` | Concurrency Stress Test |
| **FR-12** | Supplier delivery receiving and reorder alert clearing | UC-11 | `TC-INV-02` | Inventory Test |
| **FR-13** | Job card completion and quality control sign-off | UC-12 | `TC-JOB-02` | Workflow Test |
| **FR-14** | Final tax invoice generation with line items and VAT | UC-13 | `TC-BILL-01` | Financial Logic Test |
| **FR-15** | Multi-method payment recording and immutable lock | UC-13 | `TC-BILL-02` | Payment Test |
| **FR-16** | RAG AI Assistant vector search and grounded response | UC-14 | `TC-AI-01` | RAG Evaluation Test |
| **FR-17** | Customer portal live repair stepper and PDF receipts | UC-15 | `TC-PORT-01` | Customer UAT Test |
| **FR-18** | Executive revenue KPI computation and RSS news feed | UC-16 | `TC-REP-01` | Analytics Test |

# Appendix E: To Be Determined (TBD) List
| Item ID | Domain Area | Pending Decision / Requirement Description | Owner |
| :--- | :--- | :--- | :--- |
| **TBD-01** | Online Payments | Integration of automated payment gateways (Stripe / SSLCommerz / bKash). | Workshop Owner |
| **TBD-02** | SMS Notifications | Automated SMS dispatch on job status transitions via telecom gateway. | Service Manager |
| **TBD-03** | OBD-II Telematics | Direct import of Diagnostic Trouble Codes via Bluetooth OBD-II scanner. | Tech Lead |
| **TBD-04** | Mobile Native App | Native React Native or Flutter mobile apps for technicians and customers. | Engineering Lead |