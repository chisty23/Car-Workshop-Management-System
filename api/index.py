import os
import sys

# Add project root and car_workshop directory to Python path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAR_WORKSHOP_DIR = os.path.join(BASE_DIR, "car_workshop")

if CAR_WORKSHOP_DIR not in sys.path:
    sys.path.insert(0, CAR_WORKSHOP_DIR)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "car_workshop.settings")
os.environ.setdefault("DJANGO_USE_SQLITE", "1")
os.environ.setdefault("DJANGO_DEBUG", "False")
os.environ.setdefault("ALLOWED_HOSTS", "*")

from django.core.wsgi import get_wsgi_application

# Vercel looks for the WSGI handler named 'app'
app = get_wsgi_application()
