import os
import sys
from pathlib import Path

# Set up directory paths
CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CURRENT_DIR.parent
CAR_WORKSHOP_DIR = PROJECT_ROOT / "car_workshop"

# Ensure all search paths are present in sys.path
for p in [str(CAR_WORKSHOP_DIR), str(PROJECT_ROOT)]:
    if p not in sys.path:
        sys.path.insert(0, p)

# Set environment variables for Vercel Serverless environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "car_workshop.settings")
os.environ.setdefault("DJANGO_USE_SQLITE", "1")
os.environ.setdefault("DJANGO_DEBUG", "False")
os.environ.setdefault("ALLOWED_HOSTS", "*")
os.environ.setdefault("FIREBASE_AUTO_SYNC", "False")
os.environ.setdefault("SECRET_KEY", "django-insecure-vercel-car-workshop-live-key-99")

import django
django.setup()

# Auto-run migrations if database tables are not present
try:
    from django.core.management import call_command
    call_command("migrate", interactive=False)
except Exception as e:
    print(f"Database migration notice: {e}")

from django.core.wsgi import get_wsgi_application

# Vercel WSGI entry handler
app = get_wsgi_application()
