# Car Workshop Management System - Security Documentation

This document outlines the security measures, configurations, and access control mechanisms implemented in the Django Car Workshop Management System.

## 1. Authentication
The system uses Django's built-in authentication framework with a customized User model.
- **Custom User Model**: Uses `accounts.User`, which extends Django's `AbstractUser`.
- **Authentication System**: Standard Django built-in authentication system.
- **Login**: Handled via `AuthenticationForm` (customized as `LoginForm` with Bootstrap styling). Authenticated users are redirected away from the login page (`redirect_authenticated_user = True` on `LoginView`).
- **Signup**: Handled via `UserCreationForm` (customized as `SignupForm`).
- **Configuration**:
  - `LOGIN_URL = 'accounts:login'`
  - `LOGIN_REDIRECT_URL = 'accounts:dashboard_redirect'`
  - `LOGOUT_REDIRECT_URL = 'accounts:login'`

## 2. Authorization & Role-Based Access Control (RBAC)
The application defines four distinct user roles, and access is controlled via a custom decorator.
- **Roles**: Admin, Manager, Receptionist, Mechanic.
- **Custom Decorator (`role_required`)**: Located in `accounts/decorators.py`. It:
  - Checks if the user is authenticated (redirects to login if not).
  - Checks if the user's role is in the allowed roles list.
  - Raises `PermissionDenied` (HTTP 403) if the role is not permitted.
- **Django Groups**: Created automatically via a `post_migrate` signal: `Admin`, `Manager`, `Receptionist`, `Mechanic`.
- **Custom Permissions**: `can_view_admin_dashboard`, `can_view_manager_dashboard`, `can_view_receptionist_dashboard`, `can_view_mechanic_dashboard`.

### Role-Based View Access
- **Admin**: Full access to all views and the admin dashboard.
- **Manager**: Access to most views and the manager dashboard. Can create, edit, and delete services.
- **Receptionist**: Access to customers, vehicles, job cards, inventory, and the receptionist dashboard.
- **Mechanic**: Limited access. Can only view and edit their assigned job cards, plus access to the mechanic dashboard.

## 3. View-Level Access Control (per app)
Access to specific modules is restricted based on the user's role:
- **Customers**: Admin, Manager, Receptionist.
- **Vehicles**: Admin, Manager, Receptionist.
- **Services (List)**: Admin, Manager, Receptionist.
- **Services (Create/Edit/Delete)**: Admin, Manager only.
- **Job Cards (List)**: Admin, Manager, Receptionist, Mechanic.
- **Job Cards (Create/Delete)**: Admin, Manager, Receptionist.
- **Job Cards (Edit)**: Admin, Manager, Receptionist, Mechanic (Mechanics only for assigned jobs).
- **Job Cards (Status Update)**: Admin, Manager, Mechanic (Mechanics only for assigned jobs).
- **Inventory**: Admin, Manager, Receptionist.
- **Billing**: Admin, Manager, Receptionist.
- **Reports (Overview)**: Admin, Manager.
- **Reports (News)**: All roles.
- **Chatbot**: All roles (with role-based context filtering).

## 4. Mechanic Isolation
Mechanics operate in an isolated view to ensure they only access data relevant to their assigned tasks:
- **Job Card List**: Mechanics only see jobs assigned to them (`jobcards.filter(assigned_mechanic=request.user)`).
- **Job Card Edit & Status Update**: Mechanics attempting to edit or update a job card not assigned to them are redirected.

## 5. Django Security Middleware
The standard suite of Django security middleware is active globally:
```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
```

## 6. CSRF Protection
- **Global Protection**: `CsrfViewMiddleware` is enabled globally to protect against Cross-Site Request Forgery.
- **Forms**: All POST forms use the `{% csrf_token %}` template tag.
- **AJAX Requests**: Chatbot AJAX calls include the `X-CSRFToken` header extracted from the form's hidden CSRF token.

## 7. Password Validation
Django's built-in password validators enforce secure password policies:
```python
AUTH_PASSWORD_VALIDATORS = [
    UserAttributeSimilarityValidator,
    MinimumLengthValidator,
    CommonPasswordValidator,
    NumericPasswordValidator,
]
```

## 8. Data Protection & Referential Integrity
Foreign key `on_delete` behaviors are carefully configured to prevent accidental data loss and maintain integrity:
- `Customer → Vehicle`: `CASCADE` (Deleting a customer deletes their vehicles).
- `Customer → JobCard`: `PROTECT` (Cannot delete a customer if they have associated job cards).
- `Vehicle → JobCard`: `PROTECT` (Cannot delete a vehicle if it has associated job cards).
- `JobCard → Invoice`: `PROTECT` (Cannot delete a job card if an invoice exists).
- `Invoice → InvoiceLine`: `CASCADE`
- `Part → StockMovement`: `CASCADE`
- `User → assigned_mechanic`: `SET_NULL`
- `User → ChatHistory`: `CASCADE`

## 9. API Security (Chatbot)
The chatbot endpoint incorporates several security layers:
- **Authentication**: Endpoint requires authentication (`@login_required`).
- **Authorization**: Role check enforced via `@role_required` decorator.
- **Method Restriction**: POST-only endpoint (returns 405 Method Not Allowed for other requests).
- **Validation**: JSON payload and empty question validation are performed.
- **Data Filtering**: Role-based context filtering ensures mechanics cannot see financial data.
- **LLM Safeguards**: The LLM prompt explicitly instructs: *"Respect role-based access: do not reveal financial data to mechanics or receptionist users."*

## 10. Environment Variables & Secrets
- `SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS` are currently configured for development purposes only.
- **Credentials**: Database credentials and API keys (`OPENROUTER_API_KEY`, `OPENAI_API_KEY`) are loaded via a `.env` file.
- **Environment Loader**: A custom `.env` loader is used (avoiding external dependencies like `python-dotenv`).
- **VCS Protection**: The `.env` file is included in `.gitignore` to prevent secret leakage into version control.

## 11. Known Security Considerations (Development Mode)
The following configurations are active in development and **must** be addressed before production deployment:
- `SECRET_KEY` is hardcoded and insecure.
- `DEBUG = True` is enabled.
- `ALLOWED_HOSTS` is empty (`[]`).
- Default Database password is set to `'12345'`.
- No HTTPS enforcement.
- Missing security headers (e.g., `SECURE_BROWSER_XSS_FILTER`, `SECURE_CONTENT_TYPE_NOSNIFF`).

## 12. Production Hardening Recommendations
Before deploying the application to a production environment, the following actions must be taken:
1.  **Secret Management**: Generate a strong, unpredictable `SECRET_KEY` and inject it via environment variables.
2.  **Disable Debug Mode**: Set `DEBUG = False`.
3.  **Allowed Hosts**: Explicitly define domain names and IP addresses in `ALLOWED_HOSTS`.
4.  **Database Security**: Use strong, randomly generated passwords for database users. Do not use default credentials.
5.  **HTTPS / SSL**: Ensure the application is served over HTTPS. Configure the web server (e.g., Nginx) and Django settings (`SECURE_SSL_REDIRECT = True`).
6.  **Security Headers**: Enable additional Django security settings:
    - `SECURE_BROWSER_XSS_FILTER = True`
    - `SECURE_CONTENT_TYPE_NOSNIFF = True`
    - `SESSION_COOKIE_SECURE = True`
    - `CSRF_COOKIE_SECURE = True`
    - Configure Content Security Policy (CSP).
