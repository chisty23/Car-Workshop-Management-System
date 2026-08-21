"""
Markdown Builder for Enterprise 40+ Page SRS
Car Workshop Management System (CWMS) v1.0
"""
import os
import srs_data

def build_markdown(filename="SRS_Document.md"):
    lines = []
    def p(text=""):
        lines.append(text)

    p(f"# {srs_data.PROJECT_TITLE}")
    p(f"## {srs_data.DOC_SUBTITLE}")
    p(f"**Version:** {srs_data.DOC_VERSION}  ")
    p(f"**Status:** {srs_data.DOC_STATUS}  ")
    p(f"**Prepared by:** {srs_data.PREPARED_BY}  ")
    p(f"**Organization:** {srs_data.ORGANIZATION}  ")
    p(f"**Date:** {srs_data.CREATION_DATE}  ")
    p(f"**Standard:** {srs_data.STANDARDS_REF}  ")
    p("\n---\n")

    p("## Document Sign-Off & Approvals\n")
    p("| Role / Title | Department / Organization | Status | Date |")
    p("| :--- | :--- | :--- | :--- |")
    p("| Managing Director | Automotive Solutions Ltd. | APPROVED | 2026-08-20 |")
    p("| Lead Systems Architect | Enterprise Architecture Board | APPROVED | 2026-08-20 |")
    p("| Product Manager / BA | Product Strategy Division | APPROVED | 2026-08-19 |")
    p("| Lead QA & Security | Testing Directorate | APPROVED | 2026-08-20 |")
    p("| Workshop Floor Manager | Operations Division | APPROVED | 2026-08-18 |")
    p("\n---\n")

    p("## Revision History & Baseline Milestones\n")
    p("| Author / Role | Date | Reason For Changes | Version | Approval Date |")
    p("| :--- | :--- | :--- | :--- | :--- |")
    for a, d, r, v, ap in srs_data.REVISION_HISTORY:
        p(f"| {a} | {d} | {r} | {v} | {ap} |")
    p("\n---\n")

    p("## Table of Contents")
    p("1. [Introduction](#1-introduction)")
    p("2. [Overall Description](#2-overall-description)")
    p("3. [External Interface Requirements](#3-external-interface-requirements)")
    p("4. [Domain Model & Complete Data Dictionary](#4-domain-model--complete-database-data-dictionary)")
    p("5. [System Features & Detailed Use Cases](#5-system-features--detailed-use-cases)")
    p("6. [Other Non-Functional Requirements](#6-other-non-functional-requirements)")
    p("7. [Operational, Maintenance & Legal Requirements](#7-operational-maintenance--legal-requirements)")
    p("- [Appendix A: Comprehensive Domain Glossary](#appendix-a-comprehensive-domain-glossary)")
    p("- [Appendix C: Complete UI Form Field Catalog](#appendix-c-complete-ui-form-field-catalog)")
    p("- [Appendix D: Requirements Traceability Matrix](#appendix-d-requirements-traceability-matrix)")
    p("- [Appendix E: To Be Determined (TBD) List](#appendix-e-to-be-determined-tbd-list)")
    p("\n---\n")

    # Section 1
    p("# 1. Introduction")
    p("### 1.1 Purpose & Strategic Objectives")
    p("This Software Requirements Specification (SRS) establishes the formal functional, non-functional, and architectural requirements for the **Car Workshop Management System (CWMS) v1.0**.")
    p("- **Operational Efficiency:** Zero-loss workflow tracking across intake, diagnosis, repair, and delivery.")
    p("- **Inventory Precision:** Atomic database expressions preventing negative stock counts.")
    p("- **Customer Transparency:** Dedicated self-service portal for tracking and digital estimate approvals.")
    p("- **AI-Powered Intelligence:** RAG assistant answering staff inquiries from real-time database vectors.")
    
    p("\n### 1.2 Document Conventions & Notation")
    p("Complies with IEEE Std 830-1998 and ISO/IEC/IEEE 29148:2018. RFC 2119 requirement keywords are enforced.")

    p("\n### 1.3 Intended Audience & Stakeholder Matrix")
    p("| ID | Stakeholder Group | Description & System Focus |")
    p("| :--- | :--- | :--- |")
    for s_id, s_name, s_desc in srs_data.STAKEHOLDERS:
        p(f"| **{s_id}** | **{s_name}** | {s_desc} |")

    p("\n### 1.4 Product Scope & Business Value Drivers")
    p("CWMS replaces fragmented paper tickets with an integrated digital workflow connecting all workshop bay operations.")

    p("\n### 1.5 Applicable Standards & References")
    p("1. IEEE Std 830-1998: Recommended Practice for Software Requirements Specifications.")
    p("2. Django 6.0 Web Framework Documentation & DRF Standards.")
    p("3. PostgreSQL 16 ACID Transaction & Concurrency Documentation.")
    p("4. OWASP Top 10 Web Application Security Vulnerabilities.")
    p("\n---\n")

    # Section 2
    p("# 2. Overall Description")
    p("### 2.1 Product Perspective & Context Architecture")
    p("Standalone Django MVT web application serving Service Advisors, Technicians, Storekeepers, Managers, and Vehicle Owners over HTTPS.")

    p("\n### 2.2 Detailed Product Functions Breakdown")
    p("1. **Authentication & RBAC:** 5 user tiers (Admin, Manager, Receptionist, Mechanic, Customer).")
    p("2. **Customer & Fleet Management:** Comprehensive profiles with VIN/chassis tracking.")
    p("3. **Appointment Scheduling:** Calendar queue and express intake.")
    p("4. **Job Card Lifecycle:** 6-stage workflow with immutable status logs.")
    p("5. **Multi-Point Inspection:** 15-category vehicle health audit.")
    p("6. **Quotations & Estimates:** Itemized parts and labor quotations requiring customer digital approval.")
    p("7. **Inventory Control:** Atomic stock decrements via `F()` expressions.")
    p("8. **Invoicing & Payments:** Tax receipts, VAT calculation, and payment logging.")
    p("9. **Executive Analytics:** Revenue KPIs and Google News RSS feed.")
    p("10. **RAG AI Assistant:** Context-aware operational chat assistance.")

    p("\n### 2.3 User Classes, Personas & Detailed Characteristics")
    p("| ID | User Class | Persona & Access Scope |")
    p("| :--- | :--- | :--- |")
    for u_id, u_name, u_desc in srs_data.USER_CLASSES:
        p(f"| **{u_id}** | **{u_name}** | {u_desc} |")

    p("\n### 2.4 Operating Environment")
    p("- **Server OS:** Ubuntu Server 22.04/24.04 LTS / Windows Server 2022.")
    p("- **Runtime:** Python 3.12+, Django 6.0.6.")
    p("- **Database:** PostgreSQL 15+.")
    p("- **Browsers:** Modern Chrome, Firefox, Safari, Edge.")

    p("\n### 2.5 Design, Architecture & Implementation Constraints")
    p("- Atomic concurrency locks on stock quantities.")
    p("- CSRF and `@role_required` access controls on all endpoints.")
    p("\n---\n")

    # Section 3
    p("# 3. External Interface Requirements")
    p("### 3.1 User Interfaces & Glassmorphism Design System")
    p("Dark Theme with glassmorphism visual tokens (`#0F172A` background, frosted glass cards, cyan accents, responsive mobile navigation).")
    p("### 3.2 Hardware Interfaces")
    p("ESC/POS 80mm thermal receipt printers, network laser printers, USB barcode scanners.")
    p("### 3.3 Software Interfaces")
    p("PostgreSQL 16 via psycopg3, OpenRouter/OpenAI REST API, Google News RSS.")
    p("\n---\n")

    # Section 4
    p("# 4. Domain Model & Complete Database Data Dictionary")
    for dd in srs_data.DATA_DICTIONARIES:
        p(f"\n### Table: `{dd['table']}`")
        p(f"**Description:** {dd['desc']}\n")
        p("| Field Name | Data Type | Constraints / Index | Null | Description & Rules |")
        p("| :--- | :--- | :--- | :--- | :--- |")
        for f in dd['fields']:
            p(f"| **{f[0]}** | `{f[1]}` | {f[2]} | {f[3]} | {f[4]} |")
    p("\n---\n")

    # Section 5
    p("# 5. System Features & Detailed Use Cases")
    for uc in srs_data.USE_CASES:
        p(f"\n## {uc['id']}: {uc['name']}")
        p(f"**Primary Actors:** {uc['actors']}  ")
        p(f"**Business Trigger:** {uc['trigger']}  ")
        p(f"**Preconditions:** {uc['preconditions']}  ")
        p(f"**Post-Condition:** {uc['postcond']}  ")
        p("\n#### Basic Execution Flow:")
        p("| Line | System Actor Action | System Automated Response |")
        p("| :---: | :--- | :--- |")
        for l, a, s in uc['basic_flow']:
            p(f"| **{l}** | {a} | {s} |")
        p(f"\n**Alternate Flows:**\n{uc['alt_flows']}")
        p(f"\n**Exceptions:**\n{uc.get('exceptions', 'None')}")
        p(f"\n**Business Rules:**\n{uc['rules']}")
        p("\n---")

    # Section 6 & 7
    p("\n# 6. Other Non-Functional Requirements")
    p("### 6.1 Performance Requirements")
    p("- Page loads < 800 ms under 50 concurrent staff sessions.")
    p("- AI RAG query response < 2.5 seconds.")
    p("- Executive reports dashboard < 1.5 seconds across 10,000+ records.")
    p("### 6.2 Safety Requirements")
    p("- High-voltage EV battery and hoist hydraulic safety disclaimers printed on all inspection sheets.")
    p("### 6.3 Security Requirements")
    p("- Strict RBAC, CSRF token validation, PBKDF2 password hashing, SQL injection parameterized queries.")
    p("### 6.4 Quality Attributes")
    p("- Availability 99.9%, Transactional ACID reliability, Code modularity across 9 apps.")

    p("\n# 7. Operational, Maintenance & Legal Requirements")
    p("- PostgreSQL automated daily backups at 00:00 (RPO <= 24h, RTO <= 1h).")
    p("- Timezone standardized on `Asia/Dhaka` (UTC+6).")

    # Appendices
    p("\n# Appendix A: Comprehensive Domain Glossary")
    p("| Term | Definition |")
    p("| :--- | :--- |")
    p("| **Job Card** | Primary operational work order capturing complaints, technician, checklist, parts, and labor fees. |")
    p("| **VIN / Chassis No.** | Unique 17-character alphanumeric Vehicle Identification Number. |")
    p("| **RAG Assistant** | Retrieval-Augmented Generation AI system querying live database vector embeddings. |")
    p("| **Stock Movement** | Immutable ledger entry recording addition (in), consumption (out), or adjustments of parts. |")
    p("| **Estimate** | Formal pre-repair cost quotation requiring customer approval before work execution. |")
    p("| **RBAC** | Role-Based Access Control restricting system capabilities across 5 distinct user roles. |")

    p("\n# Appendix D: Requirements Traceability Matrix")
    p("| Req ID | Requirement Description | Use Case | Test Case ID | Verification Method |")
    p("| :--- | :--- | :--- | :--- | :--- |")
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
        ["FR-18", "Executive revenue KPI computation and RSS news feed", "UC-16", "TC-REP-01", "Analytics Test"]
    ]
    for r1, r2, r3, r4, r5 in rtm_rows:
        p(f"| **{r1}** | {r2} | {r3} | `{r4}` | {r5} |")

    p("\n# Appendix E: To Be Determined (TBD) List")
    p("| Item ID | Domain Area | Pending Decision / Requirement Description | Owner |")
    p("| :--- | :--- | :--- | :--- |")
    p("| **TBD-01** | Online Payments | Integration of automated payment gateways (Stripe / SSLCommerz / bKash). | Workshop Owner |")
    p("| **TBD-02** | SMS Notifications | Automated SMS dispatch on job status transitions via telecom gateway. | Service Manager |")
    p("| **TBD-03** | OBD-II Telematics | Direct import of Diagnostic Trouble Codes via Bluetooth OBD-II scanner. | Tech Lead |")
    p("| **TBD-04** | Mobile Native App | Native React Native or Flutter mobile apps for technicians and customers. | Engineering Lead |")

    content = "\n".join(lines)
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[SUCCESS] Generated Massive SRS Markdown at: {filename}")
    return filename

if __name__ == "__main__":
    build_markdown()
