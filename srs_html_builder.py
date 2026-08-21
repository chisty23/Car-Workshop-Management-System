"""
HTML Builder for Enterprise Software Requirements Specification (SRS)
Car Workshop Management System (CWMS) v1.0
Produces a standalone, print-ready, downloadable HTML document.
"""
import html
import srs_data

def escape(val):
    return html.escape(str(val)) if val else ""

def build_html(filename="Car_Workshop_System_SRS_Complete_v1.0.html"):
    doc = []
    
    doc.append("""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Car Workshop Management System - Software Requirements Specification</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<style>
  :root {
    --primary: #0f172a;
    --primary-light: #1e293b;
    --accent: #1e3a8a;
    --accent-blue: #0284c7;
    --bg-page: #f8fafc;
    --bg-card: #ffffff;
    --border: #e2e8f0;
    --border-dark: #cbd5e1;
    --text: #1e293b;
    --text-muted: #64748b;
    --table-header: #0f172a;
    --table-header-alt: #1e3a8a;
    --table-zebra: #f8fafc;
  }

  * { box-sizing: border-box; margin: 0; padding: 0; }
  
  body {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background: var(--bg-page);
    color: var(--text);
    line-height: 1.6;
    font-size: 14px;
    padding: 0;
  }

  .no-print-bar {
    position: sticky;
    top: 0;
    z-index: 1000;
    background: #0f172a;
    color: #ffffff;
    padding: 12px 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  }

  .no-print-bar .title {
    font-weight: 700;
    font-size: 16px;
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .btn {
    background: #0284c7;
    color: #fff;
    border: none;
    padding: 8px 16px;
    border-radius: 6px;
    font-weight: 600;
    font-size: 13px;
    cursor: pointer;
    text-decoration: none;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    transition: background 0.2s;
  }
  .btn:hover { background: #0369a1; }
  .btn-outline {
    background: transparent;
    border: 1px solid #475569;
    color: #f1f5f9;
  }
  .btn-outline:hover {
    background: #1e293b;
    color: #fff;
  }

  .document-container {
    max-width: 960px;
    margin: 30px auto;
    background: var(--bg-card);
    padding: 60px 70px;
    border-radius: 12px;
    box-shadow: 0 4px 25px rgba(0, 0, 0, 0.06);
    border: 1px solid var(--border);
  }

  .cover-page {
    min-height: 800px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    padding: 60px 20px;
    border-bottom: 2px solid var(--border);
    margin-bottom: 50px;
    page-break-after: always;
  }

  .cover-page .proj-title {
    font-size: 32px;
    font-weight: 800;
    color: var(--primary);
    margin-bottom: 12px;
    letter-spacing: -0.5px;
  }

  .cover-page .doc-type {
    font-size: 24px;
    font-weight: 700;
    color: var(--accent);
    margin-bottom: 40px;
  }

  .cover-meta-box {
    background: #f1f5f9;
    border: 1px solid var(--border-dark);
    border-radius: 8px;
    padding: 24px 40px;
    text-align: left;
    margin: 30px 0;
    width: 100%;
    max-width: 480px;
    font-size: 14px;
  }

  .cover-meta-box div {
    margin-bottom: 8px;
  }
  .cover-meta-box strong {
    color: var(--primary);
    display: inline-block;
    width: 130px;
  }

  h1.section-h1 {
    font-size: 22px;
    font-weight: 800;
    color: var(--primary);
    border-bottom: 2px solid var(--primary);
    padding-bottom: 6px;
    margin-top: 48px;
    margin-bottom: 20px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    page-break-after: avoid;
  }

  h2.section-h2 {
    font-size: 17px;
    font-weight: 700;
    color: var(--accent);
    margin-top: 28px;
    margin-bottom: 12px;
    page-break-after: avoid;
  }

  h3.section-h3 {
    font-size: 15px;
    font-weight: 600;
    color: var(--primary-light);
    margin-top: 20px;
    margin-bottom: 8px;
    page-break-after: avoid;
  }

  p {
    margin-bottom: 12px;
    color: #334155;
    text-align: justify;
  }

  ul, ol {
    margin-left: 24px;
    margin-bottom: 14px;
    color: #334155;
  }

  li {
    margin-bottom: 6px;
  }

  table {
    width: 100%;
    border-collapse: collapse;
    margin: 16px 0 24px 0;
    font-size: 13px;
    page-break-inside: avoid;
  }

  table, th, td {
    border: 1px solid var(--border-dark);
  }

  th {
    background: var(--table-header);
    color: #ffffff;
    font-weight: 600;
    padding: 10px 12px;
    text-align: left;
  }

  th.alt {
    background: var(--table-header-alt);
  }

  td {
    padding: 8px 12px;
    vertical-align: top;
    color: #1e293b;
  }

  tr:nth-child(even) td {
    background: var(--table-zebra);
  }

  .uc-card {
    background: #ffffff;
    border: 1px solid var(--border-dark);
    border-radius: 8px;
    margin-bottom: 35px;
    overflow: hidden;
    page-break-inside: avoid;
    box-shadow: 0 2px 8px rgba(0,0,0,0.03);
  }

  .uc-header {
    background: #0f172a;
    color: #ffffff;
    padding: 12px 18px;
    font-weight: 700;
    font-size: 15px;
  }

  .uc-meta-table {
    margin: 0;
    border: none;
  }
  .uc-meta-table td {
    border: 1px solid #e2e8f0;
  }
  .uc-meta-table td.label {
    width: 160px;
    font-weight: 600;
    background: #f8fafc;
    color: #0f172a;
  }

  .code-block {
    background: #0f172a;
    color: #38bdf8;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    padding: 14px 18px;
    border-radius: 6px;
    margin: 14px 0;
    overflow-x: auto;
    white-space: pre-wrap;
  }

  .note-box {
    background: #eff6ff;
    border-left: 4px solid #0284c7;
    padding: 12px 16px;
    margin: 16px 0;
    border-radius: 0 6px 6px 0;
    font-size: 13px;
    color: #1e40af;
  }

  .toc-list {
    list-style: none;
    margin-left: 0;
    padding: 0;
  }
  .toc-list li {
    padding: 4px 0;
    border-bottom: 1px dotted #cbd5e1;
    display: flex;
    justify-content: space-between;
  }
  .toc-list a {
    color: var(--accent);
    text-decoration: none;
    font-weight: 500;
  }
  .toc-list a:hover {
    text-decoration: underline;
  }

  .page-break {
    page-break-after: always;
    margin-top: 40px;
  }

  @media print {
    .no-print-bar { display: none; }
    body { background: #ffffff; font-size: 11pt; }
    .document-container {
      max-width: 100%;
      margin: 0;
      padding: 0;
      border: none;
      box-shadow: none;
    }
    .cover-page {
      min-height: 90vh;
      border-bottom: none;
    }
    .page-break { page-break-after: always; }
    h1.section-h1 { margin-top: 30px; font-size: 16pt; }
    h2.section-h2 { font-size: 13pt; }
    h3.section-h3 { font-size: 11pt; }
    th { background: #1e293b !important; color: #fff !important; -webkit-print-color-adjust: exact; }
    tr:nth-child(even) td { background: #f8fafc !important; -webkit-print-color-adjust: exact; }
    .code-block { background: #1e293b !important; color: #38bdf8 !important; -webkit-print-color-adjust: exact; }
  }
</style>
</head>
<body>

<div class="no-print-bar">
  <div class="title">
    <span>🚗 Car Workshop Management System (CWMS) — SRS v1.0</span>
  </div>
  <div style="display: flex; gap: 12px;">
    <button class="btn" onclick="window.print()">🖨️ Print / Save as PDF</button>
    <a href="Car_Workshop_System_SRS_Complete_v1.0.pdf" class="btn btn-outline" download>📥 Download PDF</a>
    <a href="Car_Workshop_System_SRS_Complete_v1.0.docx" class="btn btn-outline" download>📥 Download Word (.docx)</a>
    <a href="SRS_Document.md" class="btn btn-outline" download>📥 Download Markdown</a>
  </div>
</div>

<div class="document-container">

<!-- COVER PAGE -->
<div class="cover-page">
  <div class="proj-title">Car Workshop Management System (CWMS)</div>
  <div class="doc-type">Software Requirements Specification</div>
  
  <div class="cover-meta-box">
    <div><strong>Version:</strong> 1.0 (Approved Baseline)</div>
    <div><strong>Status:</strong> Approved</div>
    <div><strong>Prepared by:</strong> Lead Systems Architect & Directorate</div>
    <div><strong>Position:</strong> Principal Software Engineering Team</div>
    <div><strong>Organization:</strong> Automotive Solutions Ltd.</div>
    <div><strong>Creation Date:</strong> August 20, 2026</div>
    <div><strong>Standard:</strong> IEEE Std 830-1998 / ISO 29148:2018</div>
  </div>
</div>

<!-- REVISION HISTORY -->
<h1 class="section-h1" id="revision-history">Revision History</h1>
<table>
  <thead>
    <tr>
      <th>Author / Role</th>
      <th>Date</th>
      <th>Reason For Changes</th>
      <th>Version</th>
      <th>Date of Approval</th>
    </tr>
  </thead>
  <tbody>
""")
    for a, d, r, v, ap in srs_data.REVISION_HISTORY:
        doc.append(f"    <tr><td>{escape(a)}</td><td>{escape(d)}</td><td>{escape(r)}</td><td>{escape(v)}</td><td>{escape(ap)}</td></tr>")
    
    doc.append("""  </tbody>
</table>

<!-- TABLE OF CONTENTS -->
<h1 class="section-h1" id="toc">Table of Contents</h1>
<ul class="toc-list">
  <li><a href="#sec-1">1. Introduction</a> <span>Page 4</span></li>
  <li><a href="#sec-1-1">&nbsp;&nbsp;&nbsp;&nbsp;1.1 Purpose</a> <span>Page 4</span></li>
  <li><a href="#sec-1-2">&nbsp;&nbsp;&nbsp;&nbsp;1.2 Document Conventions</a> <span>Page 4</span></li>
  <li><a href="#sec-1-3">&nbsp;&nbsp;&nbsp;&nbsp;1.3 Intended Audience and Reading Suggestions</a> <span>Page 4</span></li>
  <li><a href="#sec-1-4">&nbsp;&nbsp;&nbsp;&nbsp;1.4 Product Scope</a> <span>Page 4</span></li>
  <li><a href="#sec-1-5">&nbsp;&nbsp;&nbsp;&nbsp;1.5 References</a> <span>Page 5</span></li>
  <li><a href="#sec-2">2. Overall Description</a> <span>Page 5</span></li>
  <li><a href="#sec-2-1">&nbsp;&nbsp;&nbsp;&nbsp;2.1 Product Perspective & Functions</a> <span>Page 5</span></li>
  <li><a href="#sec-2-2">&nbsp;&nbsp;&nbsp;&nbsp;2.2 User Classes and Characteristics</a> <span>Page 5</span></li>
  <li><a href="#sec-2-3">&nbsp;&nbsp;&nbsp;&nbsp;2.3 Operating Environment</a> <span>Page 6</span></li>
  <li><a href="#sec-2-4">&nbsp;&nbsp;&nbsp;&nbsp;2.4 Design and Implementation Constraints</a> <span>Page 6</span></li>
  <li><a href="#sec-2-5">&nbsp;&nbsp;&nbsp;&nbsp;2.5 User Documentation</a> <span>Page 6</span></li>
  <li><a href="#sec-2-6">&nbsp;&nbsp;&nbsp;&nbsp;2.6 Assumptions and Dependencies</a> <span>Page 7</span></li>
  <li><a href="#sec-3">3. External Interface Requirements</a> <span>Page 7</span></li>
  <li><a href="#sec-3-1">&nbsp;&nbsp;&nbsp;&nbsp;3.1 User Interfaces & Hardware Interfaces</a> <span>Page 7</span></li>
  <li><a href="#sec-3-2">&nbsp;&nbsp;&nbsp;&nbsp;3.2 Software Interfaces & Communications Interfaces</a> <span>Page 8</span></li>
  <li><a href="#sec-4">4. Domain Model</a> <span>Page 8</span></li>
  <li><a href="#sec-5">5. System Features (Detailed Use Cases)</a> <span>Page 8</span></li>
  <li><a href="#sec-6">6. Other Nonfunctional Requirements</a> <span>Page 11</span></li>
  <li><a href="#sec-6-1">&nbsp;&nbsp;&nbsp;&nbsp;6.1 Performance Requirements</a> <span>Page 11</span></li>
  <li><a href="#sec-6-2">&nbsp;&nbsp;&nbsp;&nbsp;6.2 Safety Requirements</a> <span>Page 11</span></li>
  <li><a href="#sec-6-3">&nbsp;&nbsp;&nbsp;&nbsp;6.3 Security Requirements</a> <span>Page 11</span></li>
  <li><a href="#sec-6-4">&nbsp;&nbsp;&nbsp;&nbsp;6.4 Software Quality Attributes</a> <span>Page 11</span></li>
  <li><a href="#sec-7">7. Other Requirements</a> <span>Page 12</span></li>
  <li><a href="#sec-app-a">Appendix A: Glossary</a> <span>Page 12</span></li>
  <li><a href="#sec-app-b">Appendix B: Analysis Models</a> <span>Page 12</span></li>
  <li><a href="#sec-app-c">Appendix C: Interface Examples</a> <span>Page 13</span></li>
  <li><a href="#sec-app-d">Appendix D: To Be Determined List</a> <span>Page 14</span></li>
</ul>

<div class="page-break"></div>

<!-- SECTION 1: INTRODUCTION -->
<h1 class="section-h1" id="sec-1">1. Introduction</h1>

<h2 class="section-h2" id="sec-1-1">1.1 Purpose</h2>
<p>This Software Requirements Specification (SRS) document defines the complete functional, non-functional, domain data model, and interface requirements for the <strong>Car Workshop Management System (CWMS) v1.0</strong>. The system encompasses end-to-end digital workshop operations including customer intake, vehicle profiling, appointment scheduling, digital multi-point inspections, job card tracking, parts inventory ledger, quotations and billing, business analytics, and an integrated RAG-powered AI assistant.</p>

<h2 class="section-h2" id="sec-1-2">1.2 Document Conventions</h2>
<p>This document adheres to the <strong>IEEE Std 830-1998</strong> standard structure. Requirement priority levels are indicated using standard RFC 2119 keywords: <strong>SHALL</strong> (mandatory core requirement), <strong>SHOULD</strong> (high priority recommendation), and <strong>MAY</strong> (optional extension). System identifiers follow standardized conventions: <code>UC-xx</code> for Use Cases, <code>BR-xx</code> for Business Rules, <code>NFR-xx</code> for Non-Functional Requirements, and <code>AF-xx</code> for Alternate Flows.</p>

<h2 class="section-h2" id="sec-1-3">1.3 Intended Audience and Reading Suggestions</h2>
<p>This specification serves as the formal baseline for developers, project managers, quality assurance testers, workshop managers, and executive stakeholders. The suggested reading sequence begins with the Overview in Section 2, followed by specific Use Cases in Section 5 and Interface Requirements in Section 3.</p>

<table>
  <thead>
    <tr>
      <th style="width: 80px;">ID</th>
      <th style="width: 200px;">Stakeholder</th>
      <th>Description</th>
    </tr>
  </thead>
  <tbody>
""")
    for s_id, s_name, s_desc in srs_data.STAKEHOLDERS:
        doc.append(f"    <tr><td><strong>{escape(s_id)}</strong></td><td><strong>{escape(s_name)}</strong></td><td>{escape(s_desc)}</td></tr>")
    
    doc.append("""  </tbody>
</table>

<h2 class="section-h2" id="sec-1-4">1.4 Product Scope</h2>
<p>CWMS is a centralized, web-based automotive repair and workshop resource planning application. It replaces fragmented paper job tickets, manual spreadsheets, and disconnected stock registers with a unified, high-reliability system. The scope delivers:
<ul>
  <li><strong>Digital Vehicle Check-In & Service Booking:</strong> Express intake with customer appointment queuing.</li>
  <li><strong>Job Card State Machine:</strong> Real-time workflow from pending to completed, delivered, or cancelled with immutable status auditing.</li>
  <li><strong>Automated Inventory Control:</strong> Atomic decrement of spare parts upon work order completion using database F() expressions.</li>
  <li><strong>Customer Transparency Portal:</strong> Self-service digital quotation review, live progress steppers, and tax invoice downloads.</li>
  <li><strong>AI RAG Knowledge Assistant:</strong> Real-time domain retrieval powered by vector embeddings over workshop database records.</li>
</ul>
</p>

<h2 class="section-h2" id="sec-1-5">1.5 References</h2>
<ol>
  <li>IEEE Std 830-1998: IEEE Recommended Practice for Software Requirements Specifications.</li>
  <li>ISO/IEC/IEEE 29148:2018: Systems and software engineering — Life cycle processes — Requirements engineering.</li>
  <li>Django Software Foundation: Django 6.0 Web Framework Official Documentation (2026).</li>
  <li>PostgreSQL Global Development Group: PostgreSQL 16 Concurrency, MVCC & Transaction Isolation Manual.</li>
  <li>OWASP Foundation: OWASP Top 10 Web Application Security Risks (2025/2026 Edition).</li>
</ol>

<div class="page-break"></div>

<!-- SECTION 2: OVERALL DESCRIPTION -->
<h1 class="section-h1" id="sec-2">2. Overall Description</h1>

<h2 class="section-h2" id="sec-2-1">2.1 Product Perspective</h2>
<p>The Car Workshop Management System is a self-contained, enterprise web application running within a modern Python/Django MVT architecture backed by a PostgreSQL relational database. It integrates with external AI LLM providers (OpenAI / OpenRouter API) for conversational intelligence and optional Google News RSS feeds for real-time automotive market updates.</p>

<h3 class="section-h3">Product Functions Summary</h3>
<ul>
  <li><strong>User Authentication & RBAC:</strong> Granular role-based access control (Admin, Manager, Receptionist, Mechanic, Customer).</li>
  <li><strong>Customer & Vehicle Management:</strong> Comprehensive profiles linking multi-vehicle fleets to single customer accounts.</li>
  <li><strong>Appointment & Express Intake:</strong> Online booking and reception triage converted directly into active job cards.</li>
  <li><strong>Job Card & Inspection Engine:</strong> Complete lifecycle tracking with digital multi-point inspection checklists.</li>
  <li><strong>Inventory & Stock Movement:</strong> Real-time inventory tracking with reorder thresholds and atomic movement logs.</li>
  <li><strong>Quotations, Billing & Invoicing:</strong> Auto-calculated tax invoices, line items, and payment reconciliation.</li>
  <li><strong>Executive Analytics & Reporting:</strong> Monthly revenue, profit margins, mechanic productivity, and trend charts.</li>
  <li><strong>RAG AI Assistant:</strong> Context-aware conversational assistant trained dynamically on workshop entity records.</li>
</ul>

<h2 class="section-h2" id="sec-2-2">2.2 User Classes and Characteristics</h2>
<table>
  <thead>
    <tr>
      <th style="width: 80px;">ID</th>
      <th style="width: 220px;">User classes</th>
      <th>Description</th>
    </tr>
  </thead>
  <tbody>
""")
    for u_id, u_name, u_desc in srs_data.USER_CLASSES:
        doc.append(f"    <tr><td><strong>{escape(u_id)}</strong></td><td><strong>{escape(u_name)}</strong></td><td>{escape(u_desc)}</td></tr>")

    doc.append("""  </tbody>
</table>

<h2 class="section-h2" id="sec-2-3">2.3 Operating Environment</h2>
<p>CWMS operates under the following hardware, operating system, and network specifications:
<ul>
  <li><strong>Server Platform:</strong> Linux Ubuntu 22.04 / 24.04 LTS or Windows Server 2022 / 2025.</li>
  <li><strong>Runtime & Web Server:</strong> Python 3.11 / 3.12+, Django 6.0+, Gunicorn/Uvicorn with Nginx reverse proxy.</li>
  <li><strong>Database Management System:</strong> PostgreSQL 15 / 16 (Production) with ACID-compliant relational schemas.</li>
  <li><strong>Client Environment:</strong> Modern Chromium-based browsers (Chrome, Edge 110+), Mozilla Firefox 115+, Safari 16+.</li>
  <li><strong>Shop Floor Hardware:</strong> 10-inch ruggedized Android / iPad tablets for mechanics and desktop terminals for service receptionists.</li>
</ul>
</p>

<h2 class="section-h2" id="sec-2-4">2.4 Design and Implementation Constraints</h2>
<ul>
  <li><strong>Specific Technologies:</strong> Python, Django 6.0, Django REST Framework, PostgreSQL, Bootstrap 5, Chart.js.</li>
  <li><strong>Hardware Limitations:</strong> Server must operate efficiently on a minimum of 2 vCPUs and 4GB RAM for up to 100 concurrent workshop users.</li>
  <li><strong>Binding Agreements & Development Standards:</strong> Adherence to IEEE 830-1998, PEP 8 Python code styling, and Django secure coding best practices.</li>
  <li><strong>Restrictions Imposed by Business Rules:</strong> Invoices linked to completed job cards cannot be deleted once paid; inventory decrements require atomic isolation.</li>
  <li><strong>Interfaces to Other Applications:</strong> External REST APIs for LLM generation (OpenAI / OpenRouter) and Google News RSS feeds.</li>
  <li><strong>Standard Data Exchange Format:</strong> JSON for REST endpoints, CSV for report exports, and PDF for customer receipts.</li>
  <li><strong>Design Conventions & Standards:</strong> Dark theme with glassmorphism UI tokens, responsive CSS grid, and semantic HTML5.</li>
  <li><strong>Language Requirements:</strong> Application UI and generated documents are in English; backend codebase uses Python 3.</li>
  <li><strong>Communications Protocols:</strong> HTTPS (TLS 1.3) required for all client-server communications; WSS for real-time notifications.</li>
  <li><strong>Security Considerations:</strong> OWASP Top 10 compliance, CSRF token validation on all POST requests, and PBKDF2 password hashing.</li>
</ul>

<h2 class="section-h2" id="sec-2-5">2.5 User Documentation</h2>
<p>The delivered software package includes:
<ol>
  <li><strong>Workshop Administrator & Manager Guide:</strong> System setup, user account provisioning, role mapping, and database maintenance.</li>
  <li><strong>Receptionist & Service Advisor Quick-Start:</strong> Customer onboarding, appointment booking, express check-in, and billing workflows.</li>
  <li><strong>Mechanic Workbench User Manual:</strong> Shop floor tablet navigation, multi-point inspection entry, and parts requisitions.</li>
  <li><strong>API & Database Data Dictionary:</strong> Detailed technical schema specification and REST API endpoint catalog.</li>
</ol>
</p>

<h2 class="section-h2" id="sec-2-6">2.6 Assumptions and Dependencies</h2>
<ul>
  <li><strong>Network Availability:</strong> Workshop locations maintain stable broadband Internet connectivity (minimum 10 Mbps).</li>
  <li><strong>Third-Party AI Uptime:</strong> RAG Chatbot features depend on OpenAI / OpenRouter API availability.</li>
  <li><strong>Data Backup Infrastructure:</strong> Automated daily PostgreSQL pg_dump backups are executed to an offsite secure storage bucket.</li>
</ul>

<div class="page-break"></div>

<!-- SECTION 3: EXTERNAL INTERFACE REQUIREMENTS -->
<h1 class="section-h1" id="sec-3">3. External Interface Requirements</h1>

<h2 class="section-h2" id="sec-3-1">3.1 User Interfaces</h2>
<p>The CWMS UI employs a modern dark theme with glassmorphism visual styling, responsive sidebar navigation, and role-tailored dashboards. Standard UI conventions include:
<ul>
  <li><strong>App-Shell Navigation:</strong> Fixed left sidebar with collapsible navigation links grouped by operational domain.</li>
  <li><strong>Interactive Data Tables:</strong> Real-time search filters, pagination controls, status badges, and quick-action icon dropdowns.</li>
  <li><strong>Diagnostic Modals:</strong> Fast-entry modals for adding parts, updating job statuses, and approving quotations.</li>
  <li><strong>Visual Progress Steppers:</strong> Multi-stage visual steppers displaying real-time repair progress for customer portals.</li>
</ul>
</p>

<h3 class="section-h3">Hardware Interfaces</h3>
<p>The system interfaces with standard office laser printers for PDF invoice generation, receipt slip thermal printers, barcode/QR scanners for inventory parts intake, and shop-floor diagnostic OBD-II readers via manual diagnostic code entry.</p>

<h2 class="section-h2" id="sec-3-2">3.2 Software Interfaces</h2>
<ul>
  <li><strong>PostgreSQL Database Engine:</strong> Port 5432 with connection pooling (django.db.backends.postgresql).</li>
  <li><strong>OpenAI / OpenRouter API:</strong> HTTPS REST interface (POST /v1/chat/completions) with Bearer token authentication.</li>
  <li><strong>Google News RSS Feed:</strong> HTTPS XML endpoint fetched via cached background workers with 15-minute TTL.</li>
</ul>

<h3 class="section-h3">Communications Interfaces</h3>
<p>All client-server communications use HTTPS over port 443 with TLS 1.3 encryption. REST API endpoints exchange standard JSON payloads. Asynchronous chat requests are handled via Fetch API with JSON responses.</p>

<div class="page-break"></div>

<!-- SECTION 4: DOMAIN MODEL -->
<h1 class="section-h1" id="sec-4">4. Domain Model</h1>
<p>The Car Workshop Management System domain model comprises 15 relational entities organized into core functional modules: Authentication, Customers & Fleets, Operations (Appointments & Job Cards), Technical Auditing (Inspections), Logistics (Inventory & Stock), and Finance (Estimates & Invoices).</p>

<div class="code-block">
+--------------------+        +--------------------+        +--------------------+
|      Customer      | 1    * |      Vehicle       | 1    * |    Appointment     |
|--------------------|--------|--------------------|--------|--------------------|
| id: PK             |        | id: PK             |        | id: PK             |
| full_name: Varchar |        | customer_id: FK    |        | appointment_no: Str|
| phone_number: Str  |        | plate_number: Str  |        | scheduled_date: Dt |
| email: Varchar     |        | brand: Varchar     |        | status: Enum       |
+--------------------+        +--------------------+        +--------------------+
          |                              |
          |                              | 1
          |                              |
          |                      +--------------------+        +--------------------+
          |                      |      JobCard       | 1    1 |     Inspection     |
          +--------------------->|--------------------|--------|--------------------|
          | 1                  * | id: PK             |        | id: PK             |
          |                      | job_number: Str    |        | job_card_id: FK/1-1|
          |                      | vehicle_id: FK     |        | brake_condition:Str|
          |                      | mechanic_id: FK    |        | tyre_tread_depth:St|
          |                      | status: Enum       |        | overall_health: Str|
          |                      +--------------------+        +--------------------+
          |                                | 1
          |                                |
          |                      +--------------------+        +--------------------+
          |                      |      Invoice       | 1    * |    InvoiceLine     |
          +--------------------->|--------------------|--------|--------------------|
            1                  * | id: PK             |        | id: PK             |
                                 | invoice_number: Str|        | invoice_id: FK     |
                                 | job_card_id: FK/1-1|        | line_type: Enum    |
                                 | total_amount: Dec  |        | line_total: Decimal|
                                 +--------------------+        +--------------------+
</div>

<div class="page-break"></div>

<!-- SECTION 5: SYSTEM FEATURES (USE CASES) -->
<h1 class="section-h1" id="sec-5">5. System Features (Detailed Use Cases)</h1>
""")

    for idx, uc in enumerate(srs_data.USE_CASES, 1):
        doc.append(f"""
<div class="uc-card" id="uc-{idx:02d}">
  <div class="uc-header">{escape(uc['id'])}: {escape(uc['name'])}</div>
  <table class="uc-meta-table">
    <tr>
      <td class="label">Brief Description:</td>
      <td>{escape(uc['name'])}. Detailed business process for {escape(uc['actors'])}.</td>
    </tr>
    <tr>
      <td class="label">Business Trigger:</td>
      <td>{escape(uc['trigger'])}</td>
    </tr>
    <tr>
      <td class="label">Preconditions:</td>
      <td>{escape(uc['preconditions'])}</td>
    </tr>
  </table>

  <table>
    <thead>
      <tr>
        <th colspan="3" class="alt">Basic Flow: Standard Operational Execution</th>
      </tr>
      <tr>
        <th style="width: 50px;">Line</th>
        <th style="width: 45%;">System Actor Action</th>
        <th>System Response</th>
      </tr>
    </thead>
    <tbody>
""")
        for step_no, actor_act, sys_resp in uc['basic_flow']:
            doc.append(f"""      <tr>
        <td><strong>{step_no}</strong></td>
        <td>{escape(actor_act)}</td>
        <td>{escape(sys_resp)}</td>
      </tr>""")

        doc.append(f"""    </tbody>
  </table>

  <table>
    <tr>
      <td class="label" style="width: 160px; font-weight: 600; background: #f8fafc;">Post Condition:</td>
      <td>{escape(uc['postcond'])}</td>
    </tr>
    <tr>
      <td class="label" style="font-weight: 600; background: #f8fafc;">Alternate Flows:</td>
      <td><pre style="font-family: inherit; white-space: pre-wrap; margin:0;">{escape(uc['alt_flows'])}</pre></td>
    </tr>
    <tr>
      <td class="label" style="font-weight: 600; background: #f8fafc;">Business Rules:</td>
      <td><pre style="font-family: inherit; white-space: pre-wrap; margin:0;">{escape(uc['rules'])}</pre></td>
    </tr>
  </table>
</div>
""")

    doc.append("""
<div class="page-break"></div>

<!-- SECTION 6: OTHER NONFUNCTIONAL REQUIREMENTS -->
<h1 class="section-h1" id="sec-6">6. Other Nonfunctional Requirements</h1>

<h2 class="section-h2" id="sec-6-1">6.1 Performance Requirements</h2>
<ul>
  <li><strong>NFR-P1: Web Response Latency:</strong> 95% of standard CRUD page requests shall render in less than 400 milliseconds under a nominal load of 50 concurrent staff users.</li>
  <li><strong>NFR-P2: Database Query Optimization:</strong> Complex reporting queries spanning over 100,000 historic work orders shall complete within 1.5 seconds using optimized indexed foreign keys.</li>
  <li><strong>NFR-P3: RAG AI Response Time:</strong> Context retrieval and vector search shall execute within 250 milliseconds; total streaming LLM completion under 2.5 seconds.</li>
</ul>

<h2 class="section-h2" id="sec-6-2">6.2 Safety Requirements</h2>
<ul>
  <li><strong>NFR-S1: Multi-Point Inspection Traceability:</strong> Critical vehicle safety checks (brake pad thickness, steering play, tyre tread depth) must require explicit technician validation before job card sign-off.</li>
  <li><strong>NFR-S2: Immutable Audit Logging:</strong> Status transitions from 'pending' to 'delivered' are permanently recorded with timestamps and mechanic user IDs to establish legal liability trails.</li>
</ul>

<h2 class="section-h2" id="sec-6-3">6.3 Security Requirements</h2>
<ul>
  <li><strong>NFR-SEC1: Authentication & Encryption:</strong> Passwords stored using PBKDF2 with SHA-256 hash algorithms; all browser sessions secured via HTTPS/TLS 1.3.</li>
  <li><strong>NFR-SEC2: Role-Based Access Control:</strong> Strict server-side verification ensuring mechanics access only assigned job cards and customers access only owned vehicles.</li>
  <li><strong>NFR-SEC3: CSRF & SQL Injection Protection:</strong> Django built-in CSRF middleware and parameterized ORM queries enforced across all endpoints.</li>
</ul>

<h2 class="section-h2" id="sec-6-4">6.4 Software Quality Attributes</h2>
<table>
  <thead>
    <tr>
      <th style="width: 180px;">Quality Attribute</th>
      <th>Specification & Verifiable Criteria</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><strong>Availability</strong></td><td>99.9% uptime during workshop operating hours (07:00 – 21:00, 6 days/week).</td></tr>
    <tr><td><strong>Maintainability</strong></td><td>Modular Django architecture adhering to standard PEP 8 conventions with automated test suites.</td></tr>
    <tr><td><strong>Reliability</strong></td><td>Atomic transactional rollbacks on multi-table billing operations to guarantee zero financial desynchronization.</td></tr>
    <tr><td><strong>Usability</strong></td><td>Responsive dark theme glassmorphism interface optimized for shop-floor tablet touch screens and desktop monitors.</td></tr>
    <tr><td><strong>Portability</strong></td><td>Standard containerized environment deployable on Linux (Ubuntu 22.04/24.04) and Windows Server.</td></tr>
  </tbody>
</table>

<div class="page-break"></div>

<!-- SECTION 7: OTHER REQUIREMENTS -->
<h1 class="section-h1" id="sec-7">7. Other Requirements</h1>
<ul>
  <li><strong>Database Backup & Disaster Recovery:</strong> Automated nightly PostgreSQL backups with point-in-time recovery capabilities.</li>
  <li><strong>Internationalization & Localization:</strong> Default timezone set to Asia/Dhaka with multi-currency decimal support.</li>
  <li><strong>Legal & Tax Compliance:</strong> Invoices format compliant with standard VAT and automotive service taxation guidelines.</li>
</ul>

<!-- APPENDIX A: GLOSSARY -->
<h1 class="section-h1" id="sec-app-a">Appendix A: Comprehensive Domain Glossary</h1>
<table>
  <thead>
    <tr>
      <th style="width: 180px;">Term</th>
      <th>Description</th>
    </tr>
  </thead>
  <tbody>
""")
    for term, definition in srs_data.GLOSSARY:
        doc.append(f"    <tr><td><strong>{escape(term)}</strong></td><td>{escape(definition)}</td></tr>")

    doc.append("""  </tbody>
</table>

<!-- APPENDIX B: ANALYSIS MODELS -->
<h1 class="section-h1" id="sec-app-b">Appendix B: Analysis Models</h1>
<h2 class="section-h2">B.1 Job Card State Machine Workflow</h2>
<div class="code-block">
[Appointment / Check-In] 
          |
          v
     (PENDING) ------------> [CANCELLED]
          |
          v
   (IN_PROGRESS) <---------> (WAITING_PARTS)
          |
          v
    (COMPLETED)
          |
          v
    (DELIVERED) ------------> [Invoice Paid & Vehicle Released]
</div>

<!-- APPENDIX C: INTERFACE EXAMPLES -->
<h1 class="section-h1" id="sec-app-c">Appendix C: Interface Examples & Form Field Catalog</h1>
<table>
  <thead>
    <tr>
      <th style="width: 220px;">Form & Field Name</th>
      <th>Field Specification & Validation Rules</th>
    </tr>
  </thead>
  <tbody>
""")
    for form in srs_data.FORM_SPECIFICATIONS:
        fname = form["form_name"]
        for fld in form["fields"]:
            f_name, f_type, f_rules, f_edit, f_desc = fld
            doc.append(f"    <tr><td><strong>{escape(fname)}</strong><br><code>{escape(f_name)}</code></td><td><strong>Type:</strong> {escape(f_type)} | <strong>Mode:</strong> {escape(f_edit)}<br><strong>Constraint:</strong> {escape(f_rules)}<br><small>{escape(f_desc)}</small></td></tr>")

    doc.append("""  </tbody>
</table>

<!-- APPENDIX D: TO BE DETERMINED LIST -->
<h1 class="section-h1" id="sec-app-d">Appendix D: To Be Determined (TBD) List</h1>
<table>
  <thead>
    <tr>
      <th style="width: 80px;">ID</th>
      <th style="width: 200px;">Module / Area</th>
      <th>TBD Item Description & Impact</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><strong>TBD-01</strong></td><td>Online Payment Gateway</td><td>Integration with bKash, Nagad, and SSLCommerz payment webhooks for instant digital settlement.</td></tr>
    <tr><td><strong>TBD-02</strong></td><td>WhatsApp SMS Notifications</td><td>Automated Twilio / WhatsApp Business API trigger when Job Card transitions to 'Completed'.</td></tr>
    <tr><td><strong>TBD-03</strong></td><td>OBD-II Bluetooth Telematics</td><td>Direct Bluetooth OBD-II scanner integration to auto-populate diagnostic fault codes into inspections.</td></tr>
  </tbody>
</table>

</div>
</body>
</html>
""")

    content = "".join(doc)
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
    return filename
