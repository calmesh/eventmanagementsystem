from functools import wraps

from flask import abort
from flask_login import current_user


def role_required(*allowed_roles):
    """Restrict a view to users whose role is in allowed_roles.

    Enforced strictly on the backend (not just hidden UI links), so
    direct URL access by an unauthorized role returns 403.
    """

    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(403)
            if current_user.role not in allowed_roles:
                abort(403)
            if not current_user.is_active_user:
                abort(403)
            return view_func(*args, **kwargs)

        return wrapped_view

    return decorator
