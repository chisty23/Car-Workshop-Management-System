import os
import sys
import time
import socket
import webbrowser
import threading
from pathlib import Path

# Fix console encoding for Windows command prompt / terminals
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Paths relative to this script - location independent!
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR / "car_workshop"

# Ensure car_workshop directory is in sys.path
sys.path.insert(0, str(PROJECT_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "car_workshop.settings")

# ANSI Colors for terminal output
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"


def print_banner():
    os.system("cls" if os.name == "nt" else "clear")
    banner = f"""
{CYAN}{BOLD}================================================================================{RESET}
{GREEN}{BOLD}             CAR WORKSHOP MANAGEMENT SYSTEM - INSTANT LAUNCHER                  {RESET}
{CYAN}{BOLD}================================================================================{RESET}
{DIM}   Enterprise Django Web Platform | Role-Based Access | AI Diagnostics   {RESET}
"""
    print(banner, flush=True)


def is_port_in_use(port, host="127.0.0.1"):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex((host, port)) == 0


def find_available_port(start_port=8000, max_tries=10):
    port = start_port
    while is_port_in_use(port) and max_tries > 0:
        port += 1
        max_tries -= 1
    return port


def init_django_and_database():
    """Initializes Django and ensures DB connection, falling back to SQLite if needed."""
    print(f"{CYAN}[INFO] Initializing Django application...{RESET}", flush=True)
    import django
    from django.db import connection, connections

    django.setup()

    # Check if user forced SQLite
    if os.getenv("DJANGO_USE_SQLITE") in ("1", "true", "True"):
        print(f"{YELLOW}[INFO] Using portable SQLite database (DJANGO_USE_SQLITE=1).{RESET}", flush=True)
        return

    # Test default database (PostgreSQL)
    try:
        connection.ensure_connection()
        print(f"{GREEN}[OK] Connected to PostgreSQL database successfully.{RESET}", flush=True)
    except Exception as exc:
        print(f"{YELLOW}[WARN] PostgreSQL is not reachable: {exc}{RESET}", flush=True)
        print(f"{YELLOW}[INFO] Automatically switching to portable SQLite database (db.sqlite3)...{RESET}", flush=True)
        
        # Switch to SQLite dynamically
        os.environ["DJANGO_USE_SQLITE"] = "1"
        from django.conf import settings
        sqlite_path = PROJECT_DIR / "db.sqlite3"
        settings.DATABASES["default"] = {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": sqlite_path,
        }
        connections.close_all()
        connections["default"].ensure_connection()
        print(f"{GREEN}[OK] Switched to local SQLite database successfully.{RESET}", flush=True)


def apply_migrations():
    """Runs Django database migrations."""
    from django.core.management import call_command
    print(f"{CYAN}[INFO] Checking database tables and migrations...{RESET}", flush=True)
    try:
        call_command("migrate", interactive=False, verbosity=0)
        print(f"{GREEN}[OK] Database schema is ready and up to date.{RESET}", flush=True)
    except Exception as e:
        print(f"{YELLOW}[WARN] Migration note: {e}{RESET}", flush=True)


def seed_default_users_if_empty():
    """Ensures default admin/demo accounts exist if starting on a new empty database."""
    try:
        from accounts.models import User
        if not User.objects.filter(is_superuser=True).exists() and not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@workshop.com", "admin123", role="admin")
            print(f"{GREEN}[OK] Initialized default admin user (admin / admin123).{RESET}", flush=True)
        if not User.objects.filter(username="receptionist").exists():
            User.objects.create_user("receptionist", "reception@workshop.com", "reception123", role="receptionist")
        if not User.objects.filter(username="customer").exists():
            User.objects.create_user("customer", "customer@workshop.com", "customer123", role="customer")
    except Exception:
        pass


def wait_and_open_browser(url, host="127.0.0.1", port=8000, max_wait_seconds=30):
    """Waits until the server is actively listening on the port before launching the browser."""
    def _poll_and_open():
        start_time = time.time()
        while time.time() - start_time < max_wait_seconds:
            try:
                with socket.create_connection((host, port), timeout=0.5):
                    time.sleep(0.3)
                    webbrowser.open(url)
                    return
            except (socket.error, OSError):
                time.sleep(0.3)
        # Fallback if timeout reached
        webbrowser.open(url)

    thread = threading.Thread(target=_poll_and_open, daemon=True)
    thread.start()


def main():
    print_banner()

    print(f"{CYAN}[INFO] System Environment:{RESET}", flush=True)
    print(f"   * Python Executable : {sys.executable}", flush=True)
    print(f"   * Project Location  : {PROJECT_DIR}", flush=True)
    print(flush=True)

    # Initialize Django & DB
    init_django_and_database()

    # Migrations & Seeds
    apply_migrations()
    seed_default_users_if_empty()

    # Port selection
    port = find_available_port(8000)
    server_url = f"http://127.0.0.1:{port}/"

    print(flush=True)
    print(f"{GREEN}{BOLD}================================================================================{RESET}", flush=True)
    print(f"{GREEN}{BOLD}  >> SERVER ACTIVE AT: {server_url}  {RESET}", flush=True)
    print(f"{GREEN}{BOLD}================================================================================{RESET}", flush=True)
    print(flush=True)
    print(f"{BOLD}Demo & Default Login Accounts:{RESET}", flush=True)
    print(f"  * {BOLD}Admin / Superuser:{RESET}  admin        /  admin123 (or custom)", flush=True)
    print(f"  * {BOLD}Manager:{RESET}            chisty       /  (existing password)", flush=True)
    print(f"  * {BOLD}Receptionist:{RESET}       receptionist /  reception123", flush=True)
    print(f"  * {BOLD}Mechanic:{RESET}           sushanta     /  (existing password)", flush=True)
    print(f"  * {BOLD}Customer Portal:{RESET}    customer     /  customer123", flush=True)
    print(flush=True)
    print(f"{YELLOW}[*] Opening your browser automatically once server starts...{RESET}", flush=True)
    print(f"{DIM}[*] Press Ctrl+C at any time in this console window to stop the server.{RESET}", flush=True)
    print(f"{CYAN}--------------------------------------------------------------------------------{RESET}", flush=True)
    print(flush=True)

    # Trigger browser open once server is listening
    wait_and_open_browser(server_url, host="127.0.0.1", port=port)

    # Start Django Runserver without reloader subprocess
    from django.core.management import call_command
    try:
        call_command("runserver", f"127.0.0.1:{port}", use_reloader=False)
    except KeyboardInterrupt:
        print(f"\n{YELLOW}[*] Server stopped by user. Goodbye!{RESET}", flush=True)


if __name__ == "__main__":
    main()
