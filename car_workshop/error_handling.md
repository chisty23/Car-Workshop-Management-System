# Error Handling and Resilience

This document outlines the error handling patterns, validation logic, and resilience mechanisms implemented in the Django Car Workshop Management System.

## 1. Validation Logic

### Form Validation
- All Django apps use ModelForm subclasses for input validation.
- Forms included: `CustomerForm`, `VehicleForm`, `ServiceForm`, `JobCardForm`, `JobCardStatusUpdateForm`, `PartForm`, `StockMovementForm`, `InvoiceForm`, `SignupForm`, `LoginForm`.
- Django's built-in form validation (`is_valid()` checks) is heavily utilized.
- **Pattern**: If validation fails, the form is re-rendered with errors.
  ```python
  if request.method == 'POST' and form.is_valid():
      # Process valid form
      ...
  ```
- **SignupForm Specifics**: Requires an email address and sets the default user role to 'receptionist'.

### Model-Level Validation
- **`JobCard.clean()`**: Validates that the selected vehicle belongs to the selected customer. Raises a `ValidationError` if mismatched.
- **`Invoice.save()`**: Auto-generates `invoice_number` if not set, and auto-calculates `total_amount`.
- **`JobCard.save()`**: Auto-generates `job_number` if not set.
- **`InvoiceLine.save()`**: Auto-calculates `line_total` and triggers `invoice.recalculate_totals()`.
- **`StockMovement.save()`**: Auto-updates `Part.quantity_on_hand` using `F()` expressions (only on new records to avoid double counting).

## 2. Database Integrity and Safety

### Foreign Key Protection
- **`PROTECT`**: `Customer`→`JobCard`, `Vehicle`→`JobCard`, `JobCard`→`Invoice`. Prevents accidental deletion of referenced records, raising `ProtectedError`.
- **`CASCADE`**: `Customer`→`Vehicle`, `Invoice`→`InvoiceLine`, `Part`→`StockMovement`, `JobCard`→`JobCardStatusLog`, `User`→`ChatHistory`. Ensures clean removal of dependent data.
- **`SET_NULL`**: `User`→`assigned_mechanic`, `User`→`created_by`, `User`→`recorded_by`. Preserves historical records even if a user is deleted.

### Transaction Safety
- **JobCard Status Update**: The `jobcard_status_update` view uses `transaction.atomic()` to ensure that the status change, `work_notes` update, and `JobCardStatusLog` creation all succeed or fail together.
- **ChatHistory Creation**: Uses `transaction.atomic()` to ensure message persistence.
- **Knowledge Base Sync**: Uses `transaction.atomic()` to safely update knowledge document records.

### Database Query Safety
- **Atomic Stock Updates**: `StockMovement.save()` uses `F()` expressions for atomic quantity updates to prevent race conditions.
- **Efficient Recalculation**: `Invoice.recalculate_totals()` uses `aggregate(Sum())` and `update_fields` for performant database updates.
- **N+1 Query Prevention**: `select_related` and `prefetch_related` are used throughout views to optimize queries.

## 3. Application Resilience and Failbacks

### Chatbot Error Handling (`services.py`)
- **API Resilience**: Catches `RuntimeError`, `HTTPError`, `URLError`, `TimeoutError`, `OSError`, and `json.JSONDecodeError` during remote API calls.
- **Fallback Logic**: Falls back to `_fallback_answer()` which provides rule-based responses extracted from context (e.g., checking if a question is about inventory/stock).
- **Graceful Degradation**: If no context matches, returns a standard fallback: *"I do not know based on the available workshop data."*
- **Request Parsing**: Catches `json.JSONDecodeError` on malformed requests and returns a `400` status.
- **Empty Queries**: Returns `400` with *"Question is required."* if missing.
- **Method Checking**: Returns `405` with *"Method not allowed."* on unsupported HTTP methods.

### Knowledge Base Fallbacks (`knowledge.py`)
- **Remote API Errors**: Catches `HTTPError`, `URLError`, `TimeoutError`, `OSError`, and `json.JSONDecodeError` when calling the remote embedding API.
- **Local Embedding Fallback**: If the remote API fails, it seamlessly switches to a local hash-based embedding (a 64-dimension vector).
- **Upsert Safety**: `_upsert_knowledge` uses `update_or_create` to robustly handle both new and existing records.
- **Clean Rebuilds**: `rebuild_knowledge_base` ensures a clean state by deleting all existing documents before re-indexing.

### RSS Feed Error Handling (`insights.py`)
- **Network Errors**: `_fetch_rss_feed()` catches `HTTPError`, `URLError`, `TimeoutError`, and `OSError`, returning an empty list on failure rather than crashing.
- **XML Parsing**: Catches `ET.ParseError` and handles malformed XML safely.
- **Date Parsing**: Catches `TypeError` and `ValueError` for `pub_date`, setting `published_at` to `None` if invalid.
- **Timeouts & Caching**: Uses a strict 12-second timeout for `urlopen` and a 15-minute `LocMemCache` to reduce external API dependency and load.

## 4. User Interaction Safety

### Authentication & Authorization
- **`@login_required`**: Redirects unauthenticated users to the login page (`LOGIN_URL = 'accounts:login'`).
- **`@role_required`**: Raises `PermissionDenied` (HTTP 403) to block unauthorized role access.
- **Mechanic Isolation**: If a mechanic attempts to access unassigned job cards, they are silently redirected to their dashboard without an explicit error.

### Delete Confirmation
- All delete views implement a two-step confirmation pattern to prevent accidental deletions via direct URL access:
  1. **GET**: Render a confirmation template (e.g., `module_confirm_delete.html`).
  2. **POST**: Perform the actual deletion.

### Input Sanitization
- **SQL Injection**: Django's ORM provides built-in protection against SQL injection attacks.
- **XSS**: Template auto-escaping prevents Cross-Site Scripting (XSS) attacks.
- **CSRF**: CSRF middleware protects all state-changing operations.
- **Chatbot Formatting**: Message text is safely escaped via Django template rendering (e.g., replacing newlines with `<br>`).

## 5. Signals Error Handling (`chatbot/signals.py`)
- **`sync_knowledge_on_save`**: Triggered on every model save to automatically index instances and related objects.
- **`sync_knowledge_on_delete`**: Cleans up associated knowledge documents when instances are deleted, preventing orphaned data.
- **Cascade Updates**: Automatically cascades knowledge updates to related records (e.g., updating a customer re-indexes their associated vehicles and job cards).

## 6. Test Coverage
Robust test suites ensure the reliability of error handling mechanisms:
- **`accounts/tests.py`**: Validates the signup flow.
- **`jobcards/tests.py`**: Tests vehicle-customer mismatch validation and status log creation.
- **`inventory/tests.py`**: Ensures stock movement quantity updates remain accurate.
- **`billing/tests.py`**: Tests recursive invoice line recalculations.
- **`chatbot/tests.py`**: Tests intent detection and retrieval context building.
- **`reports/tests.py`**: Validates basic report data sources.
