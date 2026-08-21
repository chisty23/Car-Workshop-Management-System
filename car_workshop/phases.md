# Development Phases: Car Workshop Management System

This document outlines the logical development phases for the Django Car Workshop Management System. The system was built incrementally, ensuring core functionalities were stable before adding advanced features and polish.

## Phase 1: Foundation & Authentication
The foundation of the system focused on setting up the project and implementing robust, role-based access control.

*   **Core Setup:** Initialized the Django project (v6.0.6) with a PostgreSQL database.
*   **Custom User Model:** Created a custom `User` model in the `accounts` app extending `AbstractUser`. Added a `role` field to support distinct user types: `admin`, `manager`, `receptionist`, and `mechanic`.
*   **Authentication & Routing:** Implemented standard authentication views (login, signup, logout) and created role-based dashboard routing, ensuring each role is directed to their specific dashboard upon login.
*   **Access Control:** Developed a custom `@role_required` decorator to secure views based on user roles.
*   **Admin & Signals:** Customized the Django admin interface for the `User` model and implemented `post_migrate` signals to automatically create necessary Groups and Permissions.

## Phase 2: Core Business Models
This phase established the foundational data entities required for workshop operations.

*   **Customers App:** Built the `Customer` model (full name, phone number, email, address) with full CRUD capabilities.
*   **Vehicles App:** Created the `Vehicle` model, linked to `Customer` via ForeignKey, tracking registration number, brand, model, year, engine/chassis numbers, and fuel type, with full CRUD support.
*   **Services App:** Implemented the `Service` model (code, name, description, standard price, active status) with full CRUD support.

## Phase 3: Workshop Operations
Focused on the core workflow of the workshop: managing repairs and services.

*   **Job Cards App:** Developed the `JobCard` model featuring an auto-generated job number, foreign keys to Customer and Vehicle, assigned mechanic, and a Many-to-Many relationship with Services.
*   **Workflow State Machine:** Implemented a robust status workflow (`pending` → `in_progress` → `waiting_parts` → `completed` → `delivered` / `cancelled`).
*   **Audit & Tracking:** Added complaint, diagnosis, and work notes fields. Created a `JobCardStatusLog` model to maintain a complete audit trail of status changes.
*   **Validation & Security:** Enforced validation to ensure a selected vehicle belongs to the chosen customer. Implemented logic so mechanics can only view and edit jobs assigned to them.

## Phase 4: Inventory Management
Added capabilities to track and manage parts and stock levels.

*   **Parts Model:** Created a `Parts` model tracking part number, name, quantity on hand, reorder levels, and unit cost.
*   **Stock Movement:** Implemented a `StockMovement` model to record in, out, and adjustment transactions. Utilized Django's `F()` expressions for safe, concurrent automatic quantity updates.
*   **Alerts:** Added logic for low stock detection when `quantity_on_hand <= reorder_level`.

## Phase 5: Billing & Invoicing
Integrated financial tracking tied to workshop operations.

*   **Invoice Model:** Developed the `Invoice` model with a OneToOne relationship to `JobCard`. Features include an auto-generated invoice number and a status workflow (`draft` → `issued` → `paid` / `void`).
*   **Line Items:** Created the `InvoiceLine` model supporting various line types (service, part, manual entry), calculating `line_total` as `quantity × unit_price`.
*   **Dynamic Calculation:** Implemented automatic recalculation of invoice totals whenever line items are added, updated, or removed.

## Phase 6: Reporting & Analytics
Built reporting tools and dashboards to provide insights into workshop performance.

*   **Stored Reports:** Created a `ReportSnapshot` model for saving historical data snapshots.
*   **Insights Engine:** Developed a comprehensive `insights.py` module generating charts for monthly revenue, profit, completed jobs, and customer growth. Added distribution metrics for services, brands, and mechanics, along with inventory status.
*   **KPI Tracking:** Implemented trend cards tracking revenue growth, average repair time, busiest days, customer retention summaries, and inventory turnover.
*   **External Integrations:** Added an automotive news feed integrating Google News RSS feeds with caching.
*   **Dashboards:** Enhanced dashboards with role-specific context to ensure relevant metrics are displayed to the right users.

## Phase 7: AI Chatbot (RAG Architecture)
Integrated an advanced AI assistant using a Retrieval-Augmented Generation (RAG) architecture.

*   **Persistence:** Created a `ChatHistory` model to persist conversations.
*   **Knowledge Base:** Implemented a `KnowledgeDocument` model with embeddings (supporting local hash-based or remote OpenAI/OpenRouter embeddings). The system indexes all major models (customers, vehicles, jobcards, services, parts, invoices, stock movements, status logs) into searchable documents.
*   **Intent Detection:** Built an intent detection system capable of routing queries (inventory, repairs, customers, mechanics, billing, services, analytics, news).
*   **RAG Implementation:** Developed a retrieval system that builds dynamic context from database queries based on detected intents. Integrated LLMs via OpenRouter/OpenAI APIs, falling back to rule-based answers when necessary.
*   **Auto-Sync & Management:** Implemented Django signals to automatically sync the knowledge base on save/delete/m2m changes, and added a `reindex_chatbot_knowledge` management command.
*   **Security:** Ensured responses are role-aware (e.g., mechanics cannot access financial data).

## Phase 8: Frontend & UX Polish
Finalized the user interface with a modern, responsive design.

*   **Design System:** Implemented a dark theme design system featuring glassmorphism (utilizing CSS variables, gradients, and backdrop-filter).
*   **Componentization:** Created reusable template components (e.g., `module_list`, `module_form`, `module_confirm_delete`) for consistency.
*   **Visualizations & Layout:** Integrated Chart.js for dashboard visualizations and built a responsive sidebar layout.
*   **Typography & Micro-interactions:** Added micro-animations and transitions, integrated Google Fonts (Inter, Space Grotesk), and implemented toast notifications and tooltips for enhanced user feedback.
