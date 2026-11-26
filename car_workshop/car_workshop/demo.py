"""Sandboxed recruiter demo-mode helpers.

Recruiters can sign in with one click and explore the whole app using real
data, under any role.  Every write they perform is rolled back at the end of
each request, so no business data — and nothing in Firestore — is ever changed.

The demo flag is tracked with a ``contextvars.ContextVar`` so it is correctly
scoped per request (and per async task), while Django signal handlers that run
inside the request see the same value and can skip their external writes.
"""
import contextvars

#: The single real ``User`` row used for every demo session.
DEMO_USERNAME = "demo"
DEMO_EMAIL = "demo@workshop.local"

#: Roles a recruiter may demo, mapped to their human-readable label.
DEMO_ROLES = {
    "manager": "Manager",
    "admin": "Admin",
    "receptionist": "Receptionist",
    "mechanic": "Mechanic",
    "customer": "Customer",
}

_demo_mode = contextvars.ContextVar("demo_mode_active", default=False)


def is_demo_mode() -> bool:
    """Return ``True`` while the current request is a sandboxed demo session."""
    return bool(_demo_mode.get())


def set_demo_mode(value: bool) -> None:
    """Set the demo-mode flag for the current request context."""
    _demo_mode.set(bool(value))
