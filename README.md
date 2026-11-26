# Car Workshop Management System

A comprehensive, full-featured Car Workshop Management System built with Django, SQLite/PostgreSQL, Bootstrap 5, and AI-powered operational tools.

## Key Features

- **Role-Based Access Control**: Tailored dashboards and consoles for Admin, Manager, Receptionist, Mechanic, and Customer.
- **Customer Portal & Virtual Garage**:
  - Vehicle management with AI Health Scorecards.
  - Dedicated **Service Appointments Booking**.
  - Interactive **Cost Quotation & Estimates Request**.
  - **Repair Work Order & Diagnostic Intake** tracking.
  - Real-time 5-stage repair progress tracking with AI Plain-English status translation.
- **Workshop Management**:
  - Technician bay allocation and Kanban workflow.
  - 13-point digital vehicle inspection sheets.
  - Inventory tracking with low-stock alerts & stock movement history.
  - Itemized Quotations, Estimates, Invoices & Receipt generation with PDF printing.
  - Automated service reminders and business analytics.

## Getting Started

### 1. Prerequisites
- Python 3.10+
- pip

### 2. Installation
```bash
# Clone the repository
git clone https://github.com/chisty23/Car-workshop-management-system.git
cd Car-workshop-management-system

# Create and activate virtual environment
python -m venv env
# On Windows:
env\Scripts\activate
# On Linux/macOS:
source env/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Run Migrations & Start Server
```bash
cd car_workshop
python manage.py migrate
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

## Recruiter Demo Mode (sandbox)

The login and home pages include one-click **Demo** buttons (Manager, Admin,
Receptionist, Mechanic, Customer). Recruiters can sign in instantly and explore
the whole app with real data.

- Every feature works normally.
- All existing records are visible.
- Nothing is saved: each demo request runs inside a database transaction that is
  always rolled back, and Firestore/chatbot sync is disabled during the demo.
- A yellow **Demo mode** banner shows the active role and an **Exit demo** button.

Implementation: `car_workshop/demo.py`, `car_workshop/demo_middleware.py`, and
the `demo_login` view in `accounts/views.py`.

## Database & Deployment

The Django app needs a relational database (PostgreSQL/SQLite); it cannot run on
Firebase Hosting or use Firestore as its ORM backend. The recommended free setup
is a free managed PostgreSQL (Neon or Supabase) for the primary database, with
Firestore kept as a read mirror for the AI assistant.

**Important (Supabase on Render):** Supabase's *direct* connection string
(`db.<ref>.supabase.co`) resolves to IPv6 only, and Render has no outbound IPv6.
Use Supabase's **Session pooler** (IPv4) instead:

```
postgresql://postgres.<PROJECT_REF>:<PASSWORD>@aws-0-<REGION>.pooler.supabase.com:5432/postgres
```

Set this as the `DATABASE_URL` env var (in Render's dashboard as a secret, or in
your local `.env`). The `render.yaml` blueprint references `DATABASE_URL` with
`sync: false`, so its value stays out of git.

- **Firestore mirror:** `python manage.py sync_to_firebase` pushes all records to
  the Firestore collections (`customers`, `vehicles`, `jobcards`, `invoices`,
  `estimates`, `appointments`, `inventory`, `services`). Auto-sync is enabled
  automatically when `FIREBASE_CREDENTIALS_JSON` (or a `firebase_key.json`) is
  present and `FIREBASE_AUTO_SYNC=True`.
- **Firebase project config:** `firebase.json`, `.firebaserc`, `firestore.rules`,
  and `firestore.indexes.json` are committed; deploy rules/indexes with
  `firebase deploy --only firestore`.
