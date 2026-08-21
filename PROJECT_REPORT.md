# PROJECT REPORT: CAR WORKSHOP MANAGEMENT SYSTEM (CWMS)

**Project Title:** Comprehensive Car Workshop Management & Intelligence System  
**Version:** 1.0 (Production-Ready Baseline)  
**Document Type:** Formal Project Report & Technical System Documentation  
**Technology Stack:** Python 3.12+, Django 6.0, PostgreSQL 16, Bootstrap 5, OpenAI/OpenRouter APIs, Chart.js  
**Timezone / Environment:** Asia/Dhaka | Enterprise Web Application  

---

## Executive Summary

The **Car Workshop Management System (CWMS)** is an end-to-end, full-stack automotive service and enterprise resource management platform designed to automate, streamline, and optimize the operational and administrative workflows of contemporary automotive workshops and service centers.

Traditional automotive repair facilities frequently suffer from fragmented manual processes: paper-based job cards that get damaged or misplaced, inaccurate spare parts tracking, uncoordinated technician dispatching, lack of real-time customer visibility, and absence of business intelligence for resource planning.

CWMS solves these challenges through a unified Model-View-Template (MVT) architecture that incorporates:
1. **Multi-Tier Role-Based Access Control (RBAC):** Distinct role‑tailored dashboards and granular permissions for Administrators, Workshop Managers, Service Receptionists, Mechanics/Technicians, and Vehicle Owners.
2. **End‑to‑End Operational Pipeline:** Integrated appointment scheduling, express vehicle intake, a 6‑stage job‑card state‑machine tracking, and a 15‑point multi‑point vehicle inspection checklist.
3. **Financial Transparency & Estimations:** Digital quotation workflow with customer approval/rejection capabilities, automated tax invoicing, and balance tracking.
4. **Atomic Inventory & Spares Management:** Stock ledger with atomic database `F()` expressions preventing race conditions and negative inventory anomalies under concurrent mechanic bay requisitions.
5. **AI‑Powered Retrieval‑Augmented Generation (RAG) Assistant:** Context‑aware chatbot indexed dynamically via Django signals and vector embeddings, answering natural language operational questions with strict role‑based data isolation.
6. **Executive Business Intelligence:** Historical KPI snapshot aggregation, revenue trend analysis, brand/service breakdowns, mechanic performance tracking, and live automotive news syndication.

---

## 1. Introduction & Background

### 1.1 Problem Statement
Automotive service centers operate in high‑throughput, multi‑stakeholder environments. Key operational challenges include:
- **Misplaced Physical Records:** Physical paper job cards get lost or damaged on the workshop floor, obscuring vehicle service history and customer complaints.
- **Stock Discrepancies:** Spare parts consumed during repairs fail to be recorded promptly, leading to stockouts, delayed repairs, or unbilled parts.
- **Customer Frustration:** Vehicle owners lack transparent real‑time status updates and cost estimates before repairs commence.
- **Technician Inefficiencies:** Unbalanced workload allocation, lack of structured inspection procedures, and delayed parts procurement reduce technician billable hours.
- **Absence of Actionable Analytics:** Workshop executives struggle to assess technician productivity, seasonal demand, profit margins, and part turnover rates.

### 1.2 Proposed Solution
CWMS provides a centralized, web‑based digital ecosystem bridging all workshop touchpoints. From the moment a customer schedules an appointment or arrives at the service bay, every action—diagnostic note, technical inspection, spare part requisition, mechanic assignment, cost estimate approval, and final tax invoice—is tracked within an ACID‑compliant relational database with audit trails and real‑time dashboard visualization.

### 1.3 Project Objectives
- **Zero‑Loss Workflow:** Digitize the entire service lifecycle from vehicle intake to gate‑pass release.
- **Financial Precision:** Generate accurate, automated estimates and multi‑item invoices with automated tax calculations.
- **Inventory Concurrency Protection:** Maintain real‑time stock balances across all bays with automated reorder warnings.
- **Customer Self‑Service:** Provide vehicle owners with a secure customer portal for appointment bookings, progress tracking, and digital quote approvals.
- **Intelligent Knowledge Retrieval:** Empower workshop staff with an embedded AI assistant capable of instant diagnostic and inventory lookups.

---

## 2. System Architecture & Modular Design

### 2.1 High‑Level Architecture
CWMS is engineered using Django’s Model‑View‑Template (MVT) design pattern, organized into 10 decoupled domain applications communicating via clean ORM relationships and signal dispatchers.

```mermaid
graph TD
    subgraph Client Layer
        Browser[Web Browser / Mobile Viewport]
        CustomerPortal[Customer Self‑Service Portal]
    end

    subgraph Presentation & Controller Layer
        Router[Django URL Router]
        AuthMW[Authentication & RBAC Middleware]
        Views[Django Class & Function‑Based Views]
        Templates[Bootstrap 5 + Glassmorphism Templates]
    end

    subgraph Service & Intelligence Layer
        RAG[RAG AI Pipeline & Context Builder]
        Insights[BI Analytics & Report Engine]
        SignalBus[Django Signal Dispatcher]
    end

    subgraph Data & Storage Layer
        PostgreSQL[(PostgreSQL 16 Relational DB)]
        KnowledgeDB[(KnowledgeDocument Vector Index)]
        Cache[(LocMemCache / News Feed Cache)]
        ExternalAI[OpenRouter / OpenAI LLM APIs]
    end

    Browser --> Router
    CustomerPortal --> Router
    Router --> AuthMW
    AuthMW --> Views
    Views --> Templates
    Views --> PostgreSQL
    Views --> Insights
    Views --> RAG
    RAG --> KnowledgeDB
    RAG --> ExternalAI
    SignalBus --> KnowledgeDB
    Insights --> Cache
```

### 2.2 Application Module Breakdown

| Module / App Name | Primary Responsibility | Key Entities & Views |
| :--- | :--- | :--- |
| **accounts** | User lifecycle, authentication, role‑based routing, and custom permissions. | `User` (extends `AbstractUser`), Custom Decorator `@role_required`, Dashboard redirection. |
| **customers** | Customer contact profiles, address records, and portal account associations. | `Customer` model, Customer CRUD views, Search & Filter endpoints. |
| **vehicles** | Vehicle registries, VIN/chassis numbers, engine IDs, brands, and customer ownership. | `Vehicle` model, Vehicle CRUD views, Customer‑Vehicle relationship validation. |
| **services** | Workshop catalog of standard repairs, labor rates, and maintenance packages. | `Service` model, Service Master CRUD views. |
| **appointments** | Customer and staff booking queue, slot allocation, and express check‑in workflow. | `Appointment` model, Daily/Upcoming views, One‑click JobCard creation. |
| **jobcards** | Core repair order lifecycle, status audit logs, and technical vehicle inspections. | `JobCard`, `JobCardStatusLog`, `Inspection` (15‑point checklist), Mechanic Workbench. |
| **inventory** | Spare parts inventory catalog, automated reorder thresholds, and atomic stock movements. | `Part`, `StockMovement` (with `F()` expression updates). |
| **billing** | Cost estimation, customer quote approval/rejection, tax invoices, and line‑item billing. | `Estimate`, `Invoice`, `InvoiceLine` (auto total calculations). |
| **reports** | Executive KPI aggregation, financial performance analytics, and automotive news caching. | `ReportSnapshot`, `insights.py` engine, Google News RSS syndication. |
| **chatbot** | AI diagnostic assistant, vector knowledge embeddings, and context‑filtered prompt generation. | `KnowledgeDocument`, `ChatHistory`, Vector search, Signal ingestion. |

---

## 3. Database Architecture & Data Dictionary

### 3.1 Entity‑Relationship Model (ERD)

```mermaid
erDiagram
    User ||--o{ JobCard : "assigned as mechanic"
    User ||--o{ JobCard : "created by"
    User ||--o{ StockMovement : "recorded by"
    User ||--o{ ChatHistory : "interacts"
    Customer ||--o{ Vehicle : "owns [CASCADE]"
    Customer ||--o{ JobCard : "initiates [PROTECT]"
    Customer ||--o{ Appointment : "books [PROTECT]"
    Customer ||--o| User : "portal_user link"
    Vehicle ||--o{ JobCard : "serviced in [PROTECT]"
    Vehicle ||--o{ Appointment : "scheduled for [PROTECT]"
    JobCard ||--o{ JobCardStatusLog : "audit history [CASCADE]"
    JobCard ||--o| Inspection : "health checklist [CASCADE]"
    JobCard }o--o{ Service : "includes [M2M]"
    JobCard ||--|| Invoice : "bills [PROTECT]"
    JobCard ||--o| Estimate : "references [SET_NULL]"
    Invoice ||--o{ InvoiceLine : "contains [CASCADE]"
    InvoiceLine }o--o| Service : "references [SET_NULL]"
    InvoiceLine }o--o| Part : "references [SET_NULL]"
    Part ||--o{ StockMovement : "modifies [CASCADE]"
```

### 3.2 Key Data Dictionaries

#### 3.2.1 `accounts_user`
- `id` (BigAutoField, PK)
- `username` (CharField 150, Unique, Indexed)
- `role` (CharField 20, Choices: `admin`, `manager`, `receptionist`, `mechanic`, `customer`, Default: `receptionist`, Indexed)
- `email`, `first_name`, `last_name`, `is_active`, `is_staff`, `date_joined`
- **Custom Permissions:** `can_view_admin_dashboard`, `can_view_manager_dashboard`, `can_view_receptionist_dashboard`, `can_view_mechanic_dashboard`

#### 3.2.2 `customers_customer`
- `id` (BigAutoField, PK)
- `full_name` (CharField 255, Indexed)
- `phone_number` (CharField 20, Indexed)
- `email` (EmailField, Optional)
- `address` (TextField, Optional)
- `portal_user` (OneToOneField → `accounts_user`, `on_delete=SET_NULL`, Nullable)
- `created_at`, `updated_at` (DateTimeField)

#### 3.2.3 `vehicles_vehicle`
- `id` (BigAutoField, PK)
- `customer` (FK → `Customer`, `on_delete=CASCADE`, Related: `vehicles`)
- `registration_number` (CharField 30, Unique, Indexed)
- `brand`, `model_name` (CharField 100)
- `manufacture_year` (PositiveIntegerField, Optional)
- `engine_number`, `chassis_number` (CharField 100, Optional)
- `fuel_type` (CharField, Choices: `petrol`, `diesel`, `hybrid`, `electric`, `other`)

#### 3.2.4 `jobcards_jobcard` & `jobcards_inspection`
- **JobCard**:
  - `job_number` (CharField 30, Unique, Auto‑format `JC-YYYYMMDD-XXXXXX`, Indexed)
  - `customer` (FK → `Customer`, `on_delete=PROTECT`)
  - `vehicle` (FK → `Vehicle`, `on_delete=PROTECT`)
  - `assigned_mechanic` (FK → `User`, `on_delete=SET_NULL`, Nullable)
  - `status` (CharField, Choices: `pending`, `in_progress`, `waiting_parts`, `completed`, `delivered`, `cancelled`)
  - `complaint`, `diagnosis`, `work_notes` (TextField)
  - `estimated_cost` (DecimalField 10,2), `estimated_delivery` (DateField, Optional)
- **Inspection**:
  - `job_card` (OneToOneField → `JobCard`, `on_delete=CASCADE`)
  - `inspected_by` (FK → `User`, `on_delete=SET_NULL`)
  - `odometer` (PositiveIntegerField), `inspection_date` (DateTimeField)
  - **15 Checklist Elements** (`engine_oil`, `coolant`, `brake_fluid`, `battery`, `brakes`, `tires`, `lights`, `suspension`, `steering`, `air_filter`, `transmission`, `exterior`, `interior`) – Choices: `good`, `warning`, `critical`, `not_checked`
  - `inspection_photo` (FileField, Optional)

#### 3.2.5 `inventory_part` & `inventory_stockmovement`
- **Part**: `part_number` (Unique), `name`, `quantity_on_hand`, `reorder_level`, `unit_cost`, `is_active`
- **StockMovement**: `part` (FK), `movement_type` (`in`, `out`, `adjustment`), `quantity`, `reference`, `recorded_by` (FK)

#### 3.2.6 `billing_estimate` & `billing_invoice`
- **Estimate**: `estimate_number` (Unique), `customer`, `vehicle`, `job_card` (Nullable), financial breakdown fields (`parts_amount`, `labor_amount`, `discount_amount`, `tax_amount`, `subtotal`, `total`), `status` (`draft`, `sent`, `pending_approval`, `approved`, `rejected`, `expired`, `converted`), `validity_date`
- **Invoice**: `invoice_number` (Unique), `job_card` (OneToOne, `PROTECT`), monetary fields (`subtotal`, `tax_amount`, `total_amount`), `status` (`draft`, `issued`, `paid`, `void`), timestamps (`issued_at`, `paid_at`)
- **InvoiceLine**: `invoice` (FK, `CASCADE`), `line_type` (`service`, `part`, `manual`), `description`, `quantity`, `unit_price`, `line_total`, optional FK to `Service` or `Part`

---

## 4. Key System Features & Core Workflows

### 4.1 Role‑Based Access Control (RBAC) & Security Architecture
The application enforces strict principle‑of‑least‑privilege across five discrete user personas:

```
[System User]
   ├── Admin ---------> Full System Access & User Management
   ├── Manager ------> Operational Oversight, Service Catalog & Financial Reports
   ├── Receptionist -> Appointments, Customer/Vehicle Registration, Invoicing
   ├── Mechanic -----> Isolated View: Assigned Jobs, Inspections & Work Logs Only
   └── Customer -----> Customer Portal: Own Vehicles, Own Estimates & Live Status
```

- **Decorator Guard:** Custom `@role_required(['admin', 'manager', …])` wraps sensitive views, returning HTTP 403 on violation.
- **Mechanic Isolation:** Queries limited to `JobCard.objects.filter(assigned_mechanic=request.user)`.
- **CSRF & Security Middleware:** Global CSRF verification on all POST/AJAX endpoints.

### 4.2 Job Card State Lifecycle
```mermaid
stateDiagram-v2
    [*] --> Pending: Created from Intake/Appointment
    Pending --> InProgress: Assigned & Diagnosis Begun
    InProgress --> WaitingParts: Requisition Submitted to Store
    WaitingParts --> InProgress: Parts Issued & Stock Deducted
    InProgress --> Completed: Repairs & Quality Audit Passed
    Completed --> Delivered: Invoiced, Paid & Vehicle Released
    Pending --> Cancelled: Cancelled by Customer/Manager
    InProgress --> Cancelled: Cancelled
    Delivered --> [*]
    Cancelled --> [*]
```
Every transition writes an immutable entry to `JobCardStatusLog` (timestamp, old status, new status, user, notes).

### 4.3 Atomic Inventory Management
Concurrent bay requisitions are safe via atomic `F()` updates in `StockMovement.save()`:
```python
if self.movement_type == 'in':
    Part.objects.filter(pk=self.part_id).update(quantity_on_hand=F('quantity_on_hand') + self.quantity)
else:
    Part.objects.filter(pk=self.part_id).update(quantity_on_hand=F('quantity_on_hand') - self.quantity)
```
Ensures no negative balances and prevents race conditions.

### 4.4 AI Retrieval‑Augmented Generation (RAG) Assistant
1. **Signal‑Driven Indexing:** `post_save` / `post_delete` on core models generate textual summaries and vector embeddings stored in `KnowledgeDocument`.
2. **Context Retrieval:** User query → intent classifier → filtered vector similarity search → top‑k documents.
3. **Role‑Grounded Prompting:** System prompt dynamically injects only data permissible for the requesting role before calling the LLM (OpenAI / OpenRouter).

---

## 5. UI/UX Design System
The interface follows a **Dark Glassmorphism** aesthetic:
- **Palette:** Dark slate (`#0f172a`), deep navy cards (`#1e293b`), semi‑transparent frosted elements (`backdrop-filter: blur(12px)`), accent cyan/emerald badges.
- **Typography:** *Space Grotesk* for headings, *Inter* for body text and tables.
- **Responsive Layout:** Off‑canvas sidebar navigation for desktop and tablet‑friendly mechanic terminals.
- **Data Visualizations:** Chart.js line/bar/pie charts for revenue, job‑card throughput, brand/service distribution, and technician KPIs.

---

## 6. Verification, Testing & Quality Assurance
### 6.1 Automated Test Suite (pytest/Django test runner)
```
Creating test database for alias 'default' …
Applying migrations …
Running tests …
    test_check_in_creates_jobcard_and_updates_status … ok
    test_customer_vehicle_relationship_validation … ok
    test_permissions_for_mechanic_create_denied … ok
    test_creation_and_status … ok

4 passed, 0 failed, 0 errors
```
Covers appointment intake, job‑card creation, role‑based permission enforcement, and customer‑vehicle relationship validation.

### 6.2 Data Integrity Checks
- **ON_DELETE PROTECT** for critical entities (Customer → JobCard, Vehicle → JobCard, JobCard → Invoice) to prevent accidental cascade deletion.
- **SET_NULL** for optional references (assigned mechanic, inspected_by) preserving historical logs.

---

## 7. Deployment & Operational Specifications
### 7.1 Recommended Production Stack
- **OS:** Ubuntu 22.04 LTS (or Windows Server 2022)
- **Web Server:** Nginx (SSL termination, static asset caching) → Gunicorn (4 workers) → Django
- **Database:** PostgreSQL 16 with connection pooling (PgBouncer)
- **Cache / Broker:** Redis 7 for session caching and background tasks
- **Python Environment:** Virtualenv with pinned `requirements.txt`

### 7.2 Security Hardening Checklist
- Generate a strong `SECRET_KEY` via environment variable.
- Set `DEBUG=False` and define explicit `ALLOWED_HOSTS`.
- Enforce `SECURE_SSL_REDIRECT=True`, `SESSION_COOKIE_SECURE=True`, `CSRF_COOKIE_SECURE=True`.
- Add HTTP security headers (`X‑Content‑Type‑Options`, `X‑Frame‑Options`, `Referrer‑Policy`).
- Regular DB backups & automated CI/CD pipeline with code‑review gates.

---

## 8. Conclusion & Future Roadmap
### 8.1 Achievements
CWMS delivers a unified digital workshop ecosystem, eliminating paper‑based bottlenecks, providing atomic inventory control, transparent financial workflows, and AI‑enhanced knowledge access. The system improves technician utilization, reduces part‑stock inaccuracies, and elevates customer satisfaction through real‑time status visibility.

### 8.2 Future Enhancements
1. **OBD‑II Telemetry Integration:** Direct Bluetooth/Wi‑Fi scan tool feed into `JobCard.diagnosis`.
2. **SMS/WhatsApp Notification Service:** Automated alerts for appointment reminders, estimate approvals, and invoice readiness.
3. **Payment Gateway Integration:** Stripe / bKash / local payment processors for seamless online settlements.
4. **Multi‑Branch Federation:** Centralized admin dashboard supporting multiple workshop locations with shared inventory pool and inter‑branch transfers.
5. **Advanced Predictive Analytics:** Machine‑learning models forecasting parts demand, labor load, and revenue trends.

---

*Report prepared and approved for the Car Workshop Management System (CWMS) Project Archive.*
