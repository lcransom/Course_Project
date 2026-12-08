# Authors: Levi Ransom, Roger Major
# Date: 12/03/2026
# File: __init__.py
# Description: Create the Flask application, register routes, and configure error handling.

import os

import click
from flask import Flask, flash, redirect, render_template, url_for
from sqlalchemy.exc import SQLAlchemyError
from flask_wtf.csrf import CSRFProtect

from app.auth.auth_exceptions import (
    AccessDeniedError,
    AuthDataError,
    AuthError,
    DuplicateAccountError,
    InvalidCredentialsError,
)
from app.auth.auth_manager import AuthManager
from database import initialize_database, migrate_existing_schema
from extensions import db, login_manager


def create_app(test_config=None):
    app = Flask(__name__)
    secret_key = os.environ.get("SECRET_KEY")
    if os.environ.get("FLASK_ENV") == "production" and not secret_key:
        raise RuntimeError("Set the SECRET_KEY environment variable in production.")
    app.config.from_mapping(
        SECRET_KEY=secret_key or "fittrack-development-key-change-before-deployment",
        MAX_CONTENT_LENGTH=4 * 1024 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("FLASK_ENV") == "production",
        PROGRESS_PHOTO_FOLDER=os.path.join(app.instance_path, "progress_photos"),
    )
    if test_config:
        app.config.update(test_config)
    CSRFProtect(app)
    initialize_database(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access your workouts."
    login_manager.login_message_category = "info"

    @login_manager.user_loader
    def load_user(user_id):
        try:
            return AuthManager.get_user_by_id(int(user_id))
        except (TypeError, ValueError):
            return None

    from app.muscle_group.models import MuscleGroup
    from app.equipment.models import Equipment
    from app.workout_session.models import WorkoutCardioEntry, WorkoutSession
    from app.core.models import Exercise, WorkoutExercise

    from app.auth import auth_bp
    from app.auth import routes as auth_routes
    from app.muscle_group import muscle_group_bp
    from app.equipment import equipment_bp
    from app.workout_session import workout_session_bp
    from app.muscle_group import routes as muscle_group_routes
    from app.equipment import routes as equipment_routes
    from app.workout_session import routes as workout_routes

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(muscle_group_bp)
    app.register_blueprint(equipment_bp)
    app.register_blueprint(workout_session_bp)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.errorhandler(403)
    def access_denied(error):
        return render_template("403.html", error=error), 403

    @app.errorhandler(413)
    def request_too_large(_error):
        return render_template("413.html"), 413

    # Centralized HTTP error handlers (matching your course's pattern)
    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("404.html", error=error), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template("500.html", error=error), 500

    @app.errorhandler(AuthError)
    def handle_auth_error(error):
        if isinstance(error, InvalidCredentialsError):
            flash(str(error), "error")
            return redirect(url_for("auth.login"))
        if isinstance(error, DuplicateAccountError):
            flash(str(error), "error")
            return redirect(url_for("auth.register"))
        if isinstance(error, AccessDeniedError):
            return render_template("403.html", error=error), 403
        if isinstance(error, AuthDataError):
            db.session.rollback()
            app.logger.exception("Authentication data operation failed")
            return render_template("500.html"), 500
        flash(str(error), "error")
        return redirect(url_for("index"))

    # Backstop for any uncaught database / domain exceptions
    from app.equipment.equipment_exceptions import EquipmentDataError
    from app.muscle_group.muscle_group_exceptions import (
        MuscleGroupDataError,
        MuscleGroupNotFoundError,
    )
    from app.workout_session.workout_exceptions import WorkoutDataError

    @app.errorhandler(SQLAlchemyError)
    @app.errorhandler(EquipmentDataError)
    @app.errorhandler(MuscleGroupDataError)
    @app.errorhandler(WorkoutDataError)
    @app.errorhandler(MuscleGroupNotFoundError)
    def handle_data_error(_error):
        db.session.rollback()
        app.logger.exception("Unhandled data access error")
        return render_template("500.html"), 500

    @app.cli.command("create-admin")
    @click.option("--username", prompt=True)
    @click.option("--email", prompt=True)
    @click.password_option(confirmation_prompt=True)
    def create_admin(username, email, password):
        """Create an administrator account without exposing credentials."""
        try:
            user = AuthManager.create_account(
                username, email, password, role="admin"
            )
        except AuthError as error:
            raise click.ClickException(str(error)) from error
        click.echo(f"Administrator account '{user.username}' created.")

    with app.app_context():
        db.create_all()
        migrate_existing_schema()

    return app