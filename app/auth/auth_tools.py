# Authors: Levi Ransom, Roger Major, Rithik Saini

from functools import wraps

from flask import abort, flash, redirect, request, url_for
from flask_login import current_user

from app.auth.auth_manager import AuthManager
from extensions import login_manager


@login_manager.user_loader
def load_user(user_id):
    try:
        return AuthManager.get_user_by_id(int(user_id))
    except (TypeError, ValueError):
        return None


@login_manager.unauthorized_handler
def unauthorized_callback():
    flash("Please log in to access your workouts.", "info")
    return redirect(url_for("auth.login", next=request.full_path))


def role_required(*roles):
    allowed_roles = {role.casefold() for role in roles}
    if not allowed_roles:
        raise ValueError("At least one role must be specified.")

    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if not current_user.is_authenticated:
                return unauthorized_callback()
            if current_user.role.casefold() not in allowed_roles:
                abort(403, description="You do not have permission to access this page.")
            return view(*args, **kwargs)

        return wrapped_view

    return decorator
