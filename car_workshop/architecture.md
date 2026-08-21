# Architecture Documentation: Car Workshop Management System

## 1. System Overview

The Car Workshop Management System is a comprehensive web-based application built with Django 6.0.6. It is designed to manage day-to-day operations of an automotive workshop, including customer management, vehicle tracking, job cards (work orders), inventory, billing, and reporting. The system incorporates an advanced AI-powered chatbot assistant utilizing RAG (Retrieval-Augmented Generation) to help workshop staff access information efficiently.

### 1.1 Core Technologies
- **Backend:** Python, Django 6.0.6, Django REST Framework
- **Database:** PostgreSQL (production), SQLite (testing/development)
- **Frontend:** Django Templates, Bootstrap 5, Custom CSS (Dark theme with glassmorphism), vanilla JavaScript
- **AI Integration:** OpenRouter / OpenAI APIs
- **Timezone:** Asia/Dhaka

## 2. System Architecture

The application follows the classic Django MVT (Model-View-Template) architectural pattern, supplemented by custom services for AI and reporting.

### 2.1 High-Level Request Flow

```mermaid
sequenceDiagram
    participant User
    participant Router as Django URL Router
    participant Auth as Auth & RBAC Middleware
    participant View as Django View
    participant DB as PostgreSQL
    participant AI as External AI API
    
    User->>Router: HTTP Request (e.g., /jobcards/create/)
    Router->>Auth: Route to View
    Auth->>Auth: Check Authentication & Role
    Auth-->>Router: Access Denied (if unauthorized)
    Auth->>View: Process Request
    View->>DB: Query Models (ORM)
    DB-->>View: Return Data
    
    alt If Chatbot Request
        View->>AI: Fetch embeddings/LLM response
        AI-->>View: Return generated response
    end
    
    View->>User: Render Template / Return JSON
```

## 3. Application Modules (Django Apps)

The system is modularized into 9 distinct Django applications, each handling a specific business domain.

```mermaid
graph TD
    Accounts[accounts] --> User
    Customers[customers] --> Vehicles
    Vehicles[vehicles] --> JobCards
    Services[services] --> JobCards
    JobCards[jobcards] --> Billing
    Inventory[inventory] --> Billing
    JobCards --> Reports
    Billing --> Reports
    
    subgraph Core Apps
    Accounts
    end
    
    subgraph Operational Apps
    Customers
    Vehicles
    Services
    JobCards
    end
    
    subgraph Management Apps
    Inventory
    Billing
    Reports
    end
    
    subgraph AI Assistant
    Chatbot[chatbot]
    end
    
    Accounts -.-> Chatbot
    Customers -.-> Chatbot
    Vehicles -.-> Chatbot
    Services -.-> Chatbot
    JobCards -.-> Chatbot
    Inventory -.-> Chatbot
```

### 3.1 `accounts`
Handles user authentication and authorization.
- **Models:** Custom User model (`AbstractUser`).
- **Roles:** Admin, Manager, Receptionist, Mechanic.
- **Features:** Login/signup/logout, role-based dashboard redirection, custom `role_required` decorator, Django groups/permissions synchronization via signals.

### 3.2 `customers`
Manages workshop client data.
- **Models:** Customer (`full_name`, `phone_number`, `email`, `address`).
- **Features:** Standard CRUD views with search capabilities.

### 3.3 `vehicles`
Tracks vehicles serviced in the workshop.
- **Models:** Vehicle (`customer` FK, `registration_number`, `brand`, `model_name`, `manufacture_year`, `engine_number`, `chassis_number`, `color`, `fuel_type`, `notes`).
- **Features:** CRUD views.

### 3.4 `services`
Defines standard services offered by the workshop.
- **Models:** Service (`code`, `name`, `description`, `standard_price`, `is_active`).
- **Features:** CRUD views.

### 3.5 `jobcards`
The core operational module for managing work orders.
- **Models:** 
  - JobCard (auto-generated `job_number`, `customer` FK, `vehicle` FK, `assigned_mechanic` FK, `services` M2M, status workflow, `complaint`, `diagnosis`, `work_notes`, `estimated_cost`, `estimated_delivery`).
  - JobCardStatusLog (audit trail).
- **Status Workflow:** pending -> in_progress -> waiting_parts -> completed -> delivered -> cancelled.
- **Validation:** Enforces that a selected vehicle belongs to the selected customer.

### 3.6 `inventory`
Manages spare parts and stock levels.
- **Models:** 
  - Part (`part_number`, `name`, `quantity_on_hand`, `reorder_level`, `unit_cost`, `is_active`).
  - StockMovement (`part` FK, `movement_type` [in/out/adjustment], `quantity`).
- **Features:** Auto-updates `Part.quantity_on_hand` using atomic database `F()` expressions upon stock movement creation.

### 3.7 `billing`
Handles invoicing and financial transactions.
- **Models:** 
  - Invoice (auto-generated `invoice_number`, `job_card` OneToOne, `subtotal`, `tax_amount`, `total_amount`, `status` [draft/issued/paid/void]).
  - InvoiceLine (`line_type` [service/part/manual], `description`, `quantity`, `unit_price`, `line_total`).
- **Features:** Auto-recalculates totals when lines are added or modified.

### 3.8 `reports`
Provides business intelligence and analytics.
- **Models:** ReportSnapshot.
- **Features:** 
  - Extensive analytics via `insights.py`: monthly revenue, profit, completed jobs, customer growth, service distribution, brand distribution, mechanic performance, inventory status, trend cards, retention summary, inventory turnover.
  - Fetches automotive news from Google News RSS feeds using Django's LocMemCache (15-minute TTL).

### 3.9 `chatbot`
AI-powered workshop assistant using a RAG architecture.
- **Models:** ChatHistory, KnowledgeDocument (stores embeddings).
- **Architecture:** 
  - `knowledge.py`: Indexes all core models into KnowledgeDocument with embeddings (local hash-based or remote via OpenAI/OpenRouter).
  - `retrieval.py`: Handles intent detection and builds context dynamically from DB queries.
  - `services.py`: Interfaces with the LLM.
- **Features:** Django signals automatically sync the knowledge base on model save/delete. Includes a management command `reindex_chatbot_knowledge`.

### 3.10 `appointments`
Handles booking and check-in before workshop execution.
- **Models:** Appointment (`appointment_number`, `customer`, `vehicle`, date/time, `assigned_mechanic`, `status`, `reason`, `notes`, `created_by`).
- **Features:** Filterable appointment list, today/upcoming views, and check-in flow that opens or creates a related Job Card.

### 3.11 Customer Portal Extension (`accounts` + `customers`)
Adds authenticated customer-facing access without replacing staff workflows.
- **User Role:** `customer` role added to `accounts.User`.
- **Ownership Link:** `customers.Customer.portal_user` links one portal account to one customer record.
- **Features:** Customer dashboard, own vehicles, own appointments, own jobs, own estimates (approve/reject), own invoices.

### 3.12 Job Card Inspection Extension (`jobcards`)
Adds a linked technical inspection checklist.
- **Models:** Inspection (`OneToOne` with JobCard, checklist statuses, odometer, notes, optional file upload).
- **Features:** Inspection queue and checklist form with mechanic isolation on assigned job cards.

### 3.13 Estimate Extension (`billing`)
Adds estimate/quotation flow without replacing invoices.
- **Models:** Estimate (`estimate_number`, `customer`, `vehicle`, optional `job_card`, `services`, parts/labor/discount/tax, totals, approval fields, status).
- **Features:** Estimate CRUD, approve/reject, and convert approved estimate into existing Job Card workflow.

## 4. Key Architecture Patterns

### 4.1 Role-Based Access Control (RBAC)
Access control is enforced at the view level using a custom `role_required` decorator. Django's built-in Groups and Permissions are dynamically provisioned using signals whenever a user is created or updated.

### 4.2 Reusable Template Pattern
To maintain consistency and reduce code duplication, the frontend employs reusable common templates:
- `module_list.html`: Standard table/list view with pagination and search.
- `module_form.html`: Standard layout for create/update forms.
- `module_confirm_delete.html`: Standard confirmation dialog.

### 4.3 Database Integrity & Concurrency
- **F() Expressions:** Used in the `inventory` app to prevent race conditions when updating stock levels (`Part.quantity_on_hand = F('quantity_on_hand') + amount`).
- **Auto-generated Identifiers:** Job numbers and invoice numbers are systematically generated to ensure uniqueness and readability.

### 4.4 RAG (Retrieval-Augmented Generation) Implementation
The chatbot employs a customized RAG pipeline:
1. **Ingestion (Signals):** When a record (e.g., JobCard) is saved, a signal triggers the document embedding process.
2. **Retrieval:** User queries are analyzed for intent. Relevant context is retrieved from the `KnowledgeDocument` table using vector similarity (or metadata queries).
3. **Generation:** The retrieved context is prepended to the system prompt and sent to the LLM (OpenRouter/OpenAI) to generate an accurate, domain-specific response.

### 4.5 Configuration Management
The project utilizes a custom `.env` loader, eliminating the need for external dependencies like `python-dotenv` while keeping sensitive configuration out of source control.

## 5. Frontend Architecture

### 5.1 User Interface
- **Layout:** App-shell layout featuring a responsive sidebar navigation that toggles on mobile devices.
- **Design System:** Dark theme with "glassmorphism" elements implemented via custom CSS variables, gradients, and backdrop-filters.
- **Typography:** Google Fonts (Inter for UI text, Space Grotesk for headings/accents).

### 5.2 Static Assets
- `css/app.css`: Contains the main design system variables, glassmorphism utilities, and component overrides.
- `js/app.js`: Initializes Bootstrap components (tooltips, toasts), manages the sidebar toggle state, and instantiates Chart.js graphs.
- `chatbot/chatbot.css` & `chatbot.js`: Manages the specific UI and asynchronous fetch API calls for the chat interface.

## 6. URL Routing Strategy

- `/` -> Redirects to `accounts:home`
- `/admin/` -> Django standard admin interface
- `/accounts/` -> Authentication flow and role-specific dashboards
- `/customers/`, `/vehicles/`, `/services/`, `/jobcards/`, `/inventory/`, `/billing/` -> Module-specific CRUD operations
- `/reports/` -> Analytics dashboard and automotive news center
- `/chatbot/` -> Dedicated chat interface and API endpoint for AJAX requests
