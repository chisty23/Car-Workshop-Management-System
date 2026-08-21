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
git clone https://github.com/SushantaPaul245/Car-workshop-management-system.git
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
