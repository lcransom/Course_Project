# Authors: Levi Ransom, Roger Major, Rithik Saini

from urllib.parse import urlsplit

from flask import flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user

from app.auth.auth_manager import AuthManager
from app.auth.forms import LoginForm, RegistrationForm


class AuthController:
    @staticmethod
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("index"))
        form = RegistrationForm()
        if form.validate_on_submit():
            user = AuthManager.register_user(
                form.username.data,
                form.email.data,
                form.password.data,
            )
            login_user(user)
            flash("Your account is ready. Welcome to FitTrack!", "success")
            return redirect(url_for("workout_session.list_workouts"))
        AuthController._flash_errors(form)
        return render_template("auth/register.html", form=form)

    @staticmethod
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("index"))
        form = LoginForm()
        if form.validate_on_submit():
            user = AuthManager.authenticate_user(
                form.username.data, form.password.data
            )
            login_user(user, remember=form.remember.data)
            flash("You are now logged in.", "success")
            destination = request.args.get("next")
            if destination and AuthController._is_safe_destination(destination):
                return redirect(destination)
            return redirect(url_for("workout_session.list_workouts"))
        AuthController._flash_errors(form)
        return render_template("auth/login.html", form=form)

    @staticmethod
    def logout():
        logout_user()
        flash("You have been logged out.", "info")
        return redirect(url_for("index"))

    @staticmethod
    def _is_safe_destination(destination):
        target = urlsplit(destination)
        return (
            destination.startswith("/")
            and not destination.startswith("//")
            and not target.scheme
            and not target.netloc
        )

    @staticmethod
    def _flash_errors(form):
        if request.method == "POST":
            for field_name, errors in form.errors.items():
                for error in errors:
                    flash(f"{getattr(form, field_name).label.text}: {error}", "error")
