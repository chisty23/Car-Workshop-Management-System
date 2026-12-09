# Car Workshop Management System

[![Django CI](https://github.com/chisty23/Car-Workshop-Management-System/actions/workflows/django-ci.yml/badge.svg?branch=main)](https://github.com/chisty23/Car-Workshop-Management-System/actions/workflows/django-ci.yml)

A deployed, full-stack workshop operations platform built with Django. It connects customer and vehicle intake, repair job cards, technician workflows, inventory, estimates, invoices, service reminders, reports, and an AI-assisted workshop query experience.

**Live application:** https://car-workshop-system-rkhx.onrender.com/  
**Source code:** https://github.com/chisty23/Car-Workshop-Management-System

## Try the live demo

You can explore the deployed app without creating an account:

1. Open the [live application](https://car-workshop-system-rkhx.onrender.com/).
2. Choose **Manager**, **Admin**, **Receptionist**, **Mechanic**, or **Customer** under “Choose a role to explore”.
3. Use the role-specific dashboard and navigation to inspect the workflows.
4. Use **Exit demo** to return to the landing page.

Demo sessions run in a sandbox. Database changes are rolled back, and external Firestore/chatbot synchronization is disabled during the demo. Do not enter personal or sensitive information.

## What the application does

### Workshop operations
- Role-based access for Admin, Manager, Receptionist, Mechanic, and Customer.
- Customer and vehicle records, appointment booking, and service intake.
- Repair job cards, technician assignment, and a Kanban workflow.
- Digital vehicle inspections and repair progress tracking.
- Parts inventory with low-stock alerts and stock movement history.
- Itemized estimates, invoices, payment tracking, and PDF documents.
- Service reminders and operational reports.

### Customer portal
- Manage vehicles in a virtual garage.
- Request appointments and repair estimates.
- Follow repair progress.
- Review estimates, invoices, and receipts.

### AI assistant
- Retrieval-augmented question answering for workshop information.
- Designed to let staff query operational context using natural language.

## Technology

- **Backend:** Python, Django, Django REST Framework
- **Database:** PostgreSQL in deployment; SQLite can be used for local development
- **Frontend:** Django templates, Bootstrap 5, JavaScript
- **Integration:** Firebase Admin / Firestore synchronization when credentials are configured
- **AI:** Retrieval-augmented assistant integration

## Architecture at a glance

The Django project is split into domain apps so each part of the workshop has a clear responsibility:

| App | Responsibility |
| --- | --- |
| `accounts` | Authentication, role-based access, dashboards, demo mode |
| `customers` / `vehicles` | Customer and vehicle records |
| `appointments` | Service appointment scheduling |
| `jobcards` | Repair work orders, inspections, and Kanban workflow |
| `inventory` | Parts catalog and stock management |
| `billing` | Estimates, invoices, and payment records |
| `reports` | Operational reporting and service reminders |
| `chatbot` | AI assistant |

The demo sandbox is implemented in `car_workshop/car_workshop/demo.py`, `car_workshop/car_workshop/demo_middleware.py`, and the `demo_login` view in `car_workshop/accounts/views.py`.

## Run locally

### Requirements
- Python 3.10+
- pip

### Setup

```bash
git clone https://github.com/chisty23/Car-Workshop-Management-System.git
cd Car-Workshop-Management-System

python -m venv .venv

# Windows
.venv\\Scripts\\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

Create a local environment file using `car_workshop/.env.example` as a guide. Keep secrets and service credentials out of Git.

```bash
cd car_workshop
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/.

For local development, the project can use SQLite. To use PostgreSQL, configure `DATABASE_URL` or the PostgreSQL environment variables described in the settings.

## Deployment

The repository includes a Render blueprint in `render.yaml`, a build script, and a Gunicorn start command. The deployed service uses environment variables for its database connection and secret key.

For Supabase-hosted PostgreSQL on Render, use the Supabase Session Pooler connection string (IPv4) as `DATABASE_URL`. Keep the connection string in Render's environment settings; never commit it.

Firestore synchronization is optional and requires Firebase credentials. See `car_workshop/.env.example` and the project settings before enabling it.

## Project links

- [Live application](https://car-workshop-system-rkhx.onrender.com/)
- [GitHub repository](https://github.com/chisty23/Car-Workshop-Management-System)
- [Architecture notes](car_workshop/architecture.md)
- [Project report](PROJECT_REPORT.md)
