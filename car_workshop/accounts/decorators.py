from functools import wraps

from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect

def role_required(allowed_roles=None):
    allowed_roles = allowed_roles or []

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('accounts:login')
            if request.user.role in allowed_roles:
                return view_func(request, *args, **kwargs)
            raise PermissionDenied("You are not allowed to access this page.")

        return wrapper

    return decorator