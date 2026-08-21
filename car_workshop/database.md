# Database Documentation: Car Workshop Management System

## 1. Overview
This document outlines the database architecture for the Django Car Workshop Management System. The primary database engine is **PostgreSQL**, specified by the `car_workshop_db` database and `workshop_user` role, with an SQLite fallback configured for test environments.

The database is divided into multiple apps, encompassing user roles, customer management, vehicle details, service catalog, job card tracking, inventory management, billing, reporting, and chatbot knowledge management.

## 2. Entity Relationship Diagram

```mermaid
erDiagram
    User {
        BigAutoField id PK
        CharField username
        CharField email
        CharField role
        BooleanField is_staff
        BooleanField is_active
        DateTimeField date_joined
    }

    Customer {
        BigAutoField id PK
        CharField full_name
        CharField phone_number
        EmailField email
        TextField address
        DateTimeField created_at
        DateTimeField updated_at
    }

    Vehicle {
        BigAutoField id PK
        CharField registration_number
        CharField brand
        CharField model_name
        PositiveIntegerField manufacture_year
        CharField engine_number
        CharField chassis_number
        CharField color
        CharField fuel_type
        TextField notes
        BigAutoField customer_id FK
    }

    Service {
        BigAutoField id PK
        CharField code
        CharField name
        TextField description
        DecimalField standard_price
        BooleanField is_active
    }

    JobCard {
        BigAutoField id PK
        CharField job_number
        BigAutoField customer_id FK
        BigAutoField vehicle_id FK
        BigAutoField assigned_mechanic_id FK
        BigAutoField created_by_id FK
        CharField status
        TextField complaint
        TextField diagnosis
        TextField work_notes
        DecimalField estimated_cost
        DateField estimated_delivery
    }

    JobCardStatusLog {
        BigAutoField id PK
        BigAutoField job_card_id FK
        CharField old_status
        CharField new_status
        TextField note
        BigAutoField changed_by_id FK
        DateTimeField created_at
    }

    Part {
        BigAutoField id PK
        CharField part_number
        CharField name
        TextField description
        PositiveIntegerField quantity_on_hand
        PositiveIntegerField reorder_level
        DecimalField unit_cost
        BooleanField is_active
    }

    StockMovement {
        BigAutoField id PK
        BigAutoField part_id FK
        CharField movement_type
        PositiveIntegerField quantity
        CharField reference
        TextField notes
        BigAutoField recorded_by_id FK
        DateTimeField created_at
    }

    Invoice {
        BigAutoField id PK
        CharField invoice_number
        BigAutoField job_card_id FK
        DecimalField subtotal
        DecimalField tax_amount
        DecimalField total_amount
        CharField status
        TextField notes
        DateTimeField issued_at
        DateTimeField paid_at
    }

    InvoiceLine {
        BigAutoField id PK
        BigAutoField invoice_id FK
        CharField line_type
        CharField description
        PositiveIntegerField quantity
        DecimalField unit_price
        DecimalField line_total
        BigAutoField service_id FK
        BigAutoField part_id FK
    }

    ReportSnapshot {
        BigAutoField id PK
        CharField title
        DecimalField revenue
        PositiveIntegerField completed_jobs
        PositiveIntegerField pending_jobs
        PositiveIntegerField low_stock_alerts
        DateTimeField generated_at
    }

    ChatHistory {
        BigAutoField id PK
        BigAutoField user_id FK
        TextField message
        TextField response
        DateTimeField created_at
    }

    KnowledgeDocument {
        BigAutoField id PK
        CharField source_app
        CharField source_model
        CharField source_object_id
        CharField title
        TextField content
        JSONField metadata
        JSONField embedding
        CharField content_hash
        DateTimeField indexed_at
    }

    %% Relationships
    Customer ||--o{ Vehicle : "owns (CASCADE)"
    Customer ||--o{ JobCard : "has (PROTECT)"
    Vehicle ||--o{ JobCard : "associated with (PROTECT)"
    User ||--o{ JobCard : "assigned as mechanic (SET_NULL)"
    User ||--o{ JobCard : "created by (SET_NULL)"
    JobCard }o--o{ Service : "includes (M2M)"
    JobCard ||--o{ JobCardStatusLog : "has logs (CASCADE)"
    User ||--o{ JobCardStatusLog : "changed by (SET_NULL)"
    Part ||--o{ StockMovement : "has movements (CASCADE)"
    User ||--o{ StockMovement : "recorded by (SET_NULL)"
    JobCard ||--|| Invoice : "generates (PROTECT)"
    Invoice ||--o{ InvoiceLine : "has lines (CASCADE)"
    InvoiceLine }o--o| Service : "references (SET_NULL)"
    InvoiceLine }o--o| Part : "references (SET_NULL)"
    User ||--o{ ChatHistory : "chats (CASCADE)"

```

## 3. Detailed Table Descriptions

## 2.1 New Tables and Field Extensions (Upgrade)

### `appointments.Appointment`
- `appointment_number` (unique, indexed)
- `customer` FK -> `customers.Customer` (`PROTECT`)
- `vehicle` FK -> `vehicles.Vehicle` (`PROTECT`)
- `appointment_date` (indexed), `appointment_time`
- `reason`, `notes`
- `assigned_mechanic` FK -> `accounts.User` (`SET_NULL`)
- `status` (`scheduled`, `confirmed`, `checked_in`, `completed`, `cancelled`, `no_show`)
- `created_by` FK -> `accounts.User` (`SET_NULL`)
- `created_at`, `updated_at`

### `jobcards.Inspection`
- `job_card` `OneToOneField` -> `jobcards.JobCard` (`CASCADE`)
- `inspected_by` FK -> `accounts.User` (`SET_NULL`)
- `inspection_date`, `odometer`, `general_summary`, `mechanic_notes`
- `inspection_photo` (optional uploaded file)
- Checklist item fields (engine_oil, coolant, brake_fluid, battery, brakes, tires, lights, suspension, steering, air_filter, transmission, exterior, interior)
- Item value choices: `good`, `warning`, `critical`, `not_checked`

### `billing.Estimate`
- `estimate_number` (unique, indexed)
- `customer` FK -> `customers.Customer` (`PROTECT`)
- `vehicle` FK -> `vehicles.Vehicle` (`PROTECT`)
- `job_card` FK -> `jobcards.JobCard` (`SET_NULL`, optional)
- `services` M2M -> `services.Service`
- `parts_amount`, `labor_amount`, `discount_amount`, `tax_amount`, `subtotal`, `total`
- `validity_date`, `notes`
- `status` (`draft`, `sent`, `pending_approval`, `approved`, `rejected`, `expired`, `converted`)
- `approved_at`, `rejection_reason`
- `created_by` FK -> `accounts.User` (`SET_NULL`)
- `created_at`, `updated_at`

### `customers.Customer` extension
- `portal_user` `OneToOneField` -> `accounts.User` (`SET_NULL`, optional)

### Accounts App

#### `accounts.User` (Extends `AbstractUser`)
Manages system users including roles and permissions.
*   **Fields:**
    *   `id`: BigAutoField (PK)
    *   `role`: CharField (max: 20, choices: admin/manager/receptionist/mechanic, default: 'receptionist', indexed)
    *   Standard `AbstractUser` fields: username, password, first_name, last_name, email, is_staff, is_active, date_joined
*   **Custom Permissions:** `can_view_admin_dashboard`, `can_view_manager_dashboard`, `can_view_receptionist_dashboard`, `can_view_mechanic_dashboard`

### Customers App

#### `customers.Customer`
Stores client details.
*   **Fields:**
    *   `id`: BigAutoField (PK)
    *   `full_name`: CharField (max: 255, indexed)
    *   `phone_number`: CharField (max: 20, indexed)
    *   `email`: EmailField (blank)
    *   `address`: TextField (blank)
    *   `created_at`, `updated_at`: DateTimeField
*   **Ordering:** `['full_name']`

### Vehicles App

#### `vehicles.Vehicle`
Stores customer vehicles.
*   **Fields:**
    *   `id`: BigAutoField (PK)
    *   `customer`: FK to `Customer` (CASCADE, related: `vehicles`)
    *   `registration_number`: CharField (max: 30, unique, indexed)
    *   `brand`, `model_name`: CharField (max: 100)
    *   `manufacture_year`: PositiveIntegerField (null, blank)
    *   `engine_number`, `chassis_number`: CharField (max: 100, blank)
    *   `color`: CharField (max: 50, blank)
    *   `fuel_type`: CharField (choices: petrol/diesel/hybrid/electric/other, default: 'other')
    *   `notes`: TextField (blank)
    *   `created_at`, `updated_at`: DateTimeField
*   **Ordering:** `['registration_number']`

### Services App

#### `services.Service`
Master catalog of workshop services.
*   **Fields:**
    *   `id`: BigAutoField (PK)
    *   `code`: CharField (max: 20, unique, indexed)
    *   `name`: CharField (max: 150)
    *   `description`: TextField (blank)
    *   `standard_price`: DecimalField (max: 10, decimal_places: 2)
    *   `is_active`: BooleanField (default: True)
    *   `created_at`, `updated_at`: DateTimeField
*   **Ordering:** `['name']`

### Job Cards App

#### `jobcards.JobCard`
Represents an ongoing or completed repair/service job.
*   **Fields:**
    *   `id`: BigAutoField (PK)
    *   `job_number`: CharField (max: 30, unique, auto-generated `JC-YYYYMMDD-XXXXXX`, indexed)
    *   `customer`: FK to `Customer` (PROTECT)
    *   `vehicle`: FK to `Vehicle` (PROTECT)
    *   `assigned_mechanic`: FK to `User` (SET_NULL, null, blank)
    *   `created_by`: FK to `User` (SET_NULL, null, blank)
    *   `services`: M2M to `Service`
    *   `status`: CharField (choices: pending/in_progress/waiting_parts/completed/delivered/cancelled, default: 'pending')
    *   `complaint`: TextField
    *   `diagnosis`, `work_notes`: TextField (blank)
    *   `estimated_cost`: DecimalField (default: 0)
    *   `estimated_delivery`: DateField (null, blank)
    *   `created_at`, `updated_at`: DateTimeField
*   **Ordering:** `['-created_at']`
*   **Validation**: `vehicle` must belong to the selected `customer`.

#### `jobcards.JobCardStatusLog`
Tracks the history of status changes on a Job Card.
*   **Fields:**
    *   `id`: BigAutoField (PK)
    *   `job_card`: FK to `JobCard` (CASCADE)
    *   `old_status`, `new_status`: CharField
    *   `note`: TextField (blank)
    *   `changed_by`: FK to `User` (SET_NULL, null, blank)
    *   `created_at`: DateTimeField
*   **Ordering:** `['-created_at']`

### Inventory App

#### `inventory.Part`
Master catalog of auto parts/spares.
*   **Fields:**
    *   `id`: BigAutoField (PK)
    *   `part_number`: CharField (max: 50, unique, indexed)
    *   `name`: CharField (max: 150)
    *   `description`: TextField (blank)
    *   `quantity_on_hand`: PositiveIntegerField (default: 0)
    *   `reorder_level`: PositiveIntegerField (default: 0)
    *   `unit_cost`: DecimalField
    *   `is_active`: BooleanField (default: True)
    *   `created_at`, `updated_at`: DateTimeField
*   **Ordering:** `['name']`

#### `inventory.StockMovement`
Tracks all in/out/adjustments to part inventory.
*   **Fields:**
    *   `id`: BigAutoField (PK)
    *   `part`: FK to `Part` (CASCADE)
    *   `movement_type`: CharField (choices: in/out/adjustment)
    *   `quantity`: PositiveIntegerField
    *   `reference`: CharField (blank)
    *   `notes`: TextField (blank)
    *   `recorded_by`: FK to `User` (SET_NULL)
    *   `created_at`: DateTimeField
*   **Ordering:** `['-created_at']`
*   **Trigger**: On save, it automatically updates `Part.quantity_on_hand` using `F()` expressions.

### Billing App

#### `billing.Invoice`
Generated bills for completed job cards.
*   **Fields:**
    *   `id`: BigAutoField (PK)
    *   `invoice_number`: CharField (max: 30, unique, auto-generated `INV-XXXXXXXXXX`, indexed)
    *   `job_card`: OneToOneField to `JobCard` (PROTECT)
    *   `subtotal`, `tax_amount`, `total_amount`: DecimalField (default: 0)
    *   `status`: CharField (choices: draft/issued/paid/void, default: 'draft')
    *   `notes`: TextField (blank)
    *   `issued_at`, `paid_at`: DateTimeField
*   **Ordering:** `['-issued_at']`

#### `billing.InvoiceLine`
Line items for invoices (services, parts, manual entries).
*   **Fields:**
    *   `id`: BigAutoField (PK)
    *   `invoice`: FK to `Invoice` (CASCADE)
    *   `line_type`: CharField (choices: service/part/manual)
    *   `description`: CharField (max: 255)
    *   `quantity`: PositiveIntegerField (default: 1)
    *   `unit_price`, `line_total`: DecimalField
    *   `service`: FK to `Service` (SET_NULL)
    *   `part`: FK to `Part` (SET_NULL)
*   **Ordering:** `['id']`
*   **Trigger**: On save, automatically calculates `line_total` and recalculates overall invoice totals.

### Reports App

#### `reports.ReportSnapshot`
Static dashboard summaries generated periodically.
*   **Fields:**
    *   `id`: BigAutoField (PK)
    *   `title`: CharField
    *   `revenue`: DecimalField
    *   `completed_jobs`, `pending_jobs`, `low_stock_alerts`: PositiveIntegerField
    *   `generated_at`: DateTimeField
*   **Ordering:** `['-generated_at']`

### Chatbot App

#### `chatbot.ChatHistory`
Logs queries and responses for users interacting with the bot.
*   **Fields:**
    *   `id`: BigAutoField (PK)
    *   `user`: FK to `User` (CASCADE)
    *   `message`, `response`: TextField
    *   `created_at`: DateTimeField
*   **Ordering:** `['-created_at']`
*   **Indexes:** `[user, created_at]`

#### `chatbot.KnowledgeDocument`
Stores vectorized representations of application data for RAG.
*   **Fields:**
    *   `id`: BigAutoField (PK)
    *   `source_app`, `source_model`, `source_object_id`: CharField (indexed)
    *   `title`: CharField
    *   `content`: TextField
    *   `metadata`, `embedding`: JSONField
    *   `content_hash`: CharField (indexed)
    *   `indexed_at`: DateTimeField
*   **Constraints:** Unique constraint on `[source_app, source_model, source_object_id]`
*   **Indexes:** `[source_app, source_model]`, `[source_model, source_object_id]`

## 4. Relationships Summary

| Model A | Relation Type | Model B | `on_delete` Behavior |
| :--- | :--- | :--- | :--- |
| **Vehicle** | Foreign Key | Customer | CASCADE |
| **JobCard** | Foreign Key | Customer | PROTECT |
| **JobCard** | Foreign Key | Vehicle | PROTECT |
| **JobCard** | Foreign Key | User (Mechanic) | SET_NULL |
| **JobCard** | M2M | Service | - |
| **StatusLog** | Foreign Key | JobCard | CASCADE |
| **StockMove** | Foreign Key | Part | CASCADE |
| **StockMove** | Foreign Key | User | SET_NULL |
| **Invoice** | OneToOne | JobCard | PROTECT |
| **InvoiceLine** | Foreign Key | Invoice | CASCADE |
| **InvoiceLine** | Foreign Key | Service/Part | SET_NULL |
| **ChatHistory**| Foreign Key | User | CASCADE |

## 5. Indexing Strategy
Database indexes are intentionally placed on fields frequently used in filters, searches, or ordering to ensure robust performance as data grows.
- **Lookup Indexes**: `Customer.phone_number`, `Customer.full_name`, `Vehicle.registration_number`, `Service.code`, `Part.part_number`, `JobCard.job_number`, `Invoice.invoice_number`, and User `role`.
- **Composite Indexes**: `ChatHistory` utilizes a combined index on `[user, created_at]`. `KnowledgeDocument` relies on multi-field indexing (`[source_app, source_model]`, `[source_model, source_object_id]`) to speed up context retrieval.

## 6. Data Integrity Rules
- **Foreign Key Constraints (`on_delete`)**: 
  - Business critical core items (Job Cards, Invoices) are protected against deletion via `PROTECT` on associated entities.
  - Ownership objects (Vehicles to Customers) delete along with parents via `CASCADE`.
  - Archival records (Logs, Stock Movements) set referring users to `SET_NULL` when employees are removed from the system.
- **Validations**: A critical model constraint enforces that a `JobCard`'s `Vehicle` must belong to the `Customer` linked on the `JobCard`.
- **Auto-Calculations & Generation**:
  - `JobCard.job_number` (JC-YYYYMMDD-XXXXXX) and `Invoice.invoice_number` (INV-XXXXXXXXXX) are safely auto-generated.
  - `StockMovement` creation triggers automatic recalculation of `Part.quantity_on_hand`.
  - Saving an `InvoiceLine` updates `line_total` and recalculates the overall `Invoice` totals (subtotal, tax, total).

## 7. Performance Considerations
- **Concurrency & Locking (`F()` Expressions)**: The system utilizes Django's `F()` expressions during stock adjustments in `StockMovement` to prevent race conditions during concurrent inventory mutations.
- **Query Optimization (`select_related` / `prefetch_related`)**:
  - `select_related` is required when querying `JobCard` to efficiently fetch linked `Customer`, `Vehicle`, and `User` relations in a single query.
  - `prefetch_related` is necessary for `JobCard` instances fetching multiple `services` and `Invoice` objects loading complex `lines`.
