import os
import sys
import traceback
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CURRENT_DIR.parent
CAR_WORKSHOP_DIR = PROJECT_ROOT / "car_workshop"

for p in [str(CAR_WORKSHOP_DIR), str(PROJECT_ROOT)]:
    if p not in sys.path:
        sys.path.insert(0, p)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "car_workshop.settings")
os.environ.setdefault("DJANGO_USE_SQLITE", "1")
os.environ.setdefault("DJANGO_DEBUG", "True")
os.environ.setdefault("ALLOWED_HOSTS", "*")
os.environ.setdefault("FIREBASE_AUTO_SYNC", "False")
os.environ.setdefault("SECRET_KEY", "django-insecure-vercel-car-workshop-live-key-99")

_application = None
_migrated = False

def get_app():
    global _application, _migrated
    if _application is None:
        import django
        django.setup()
        
        if not _migrated:
            try:
                from django.core.management import call_command
                call_command("migrate", interactive=False)
                _migrated = True
            except Exception as ex:
                print(f"Migration warning: {ex}")
                
        from django.core.wsgi import get_wsgi_application
        _application = get_wsgi_application()
    return _application

def app(environ, start_response):
    try:
        handler = get_app()
        return handler(environ, start_response)
    except Exception as e:
        status = '500 Internal Server Error'
        headers = [('Content-Type', 'text/html; charset=utf-8')]
        start_response(status, headers)
        tb = traceback.format_exc()
        html = f"<html><body><h1>Django Initialization Error</h1><pre>{tb}</pre></body></html>"
        return [html.encode('utf-8')]
