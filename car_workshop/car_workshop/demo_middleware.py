"""Sandbox middleware that makes demo sessions fully non-persistent.

This middleware MUST be the last entry in ``MIDDLEWARE``.  Placed last, its
``get_response`` call runs only the view, so the ``atomic`` block it opens wraps
*only* the view's database work.  The session and message saves performed by
``SessionMiddleware`` and ``MessageMiddleware`` happen on the way back out,
*after* this middleware has already rolled back, and therefore persist normally
— which is exactly what lets the demo login (and the ``demo_mode`` flag itself)
survive across requests while every business write is discarded.

``transaction.set_rollback(True)`` (rather than toggling autocommit directly)
is used so the sandbox also behaves correctly inside Django's test runner,
which already wraps each test in an outer atomic block.
"""
from django.db import transaction

from .demo import DEMO_ROLES, set_demo_mode


class DemoModeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        session = getattr(request, "session", None)
        demo_mode = bool(session and session.get("demo_mode"))
        demo_role = (session.get("demo_role") if session else None) or "manager"

        if not demo_mode:
            set_demo_mode(False)
            return self.get_response(request)

        set_demo_mode(True)

        # Impersonate the requested role in memory only (never persisted).
        user = getattr(request, "user", None)
        if (
            user is not None
            and getattr(user, "is_authenticated", False)
            and demo_role in DEMO_ROLES
        ):
            user.role = demo_role

        try:
            # Sandbox: run the view inside a transaction that is always rolled back.
            with transaction.atomic():
                response = self.get_response(request)
                transaction.set_rollback(True)
        finally:
            set_demo_mode(False)

        return response
