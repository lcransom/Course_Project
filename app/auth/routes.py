# Authors: Levi Ransom, Roger Major, Rithik Saini

from flask_login import login_required

from app.auth import auth_bp
from app.auth.auth_controller import AuthController


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    return AuthController.register()


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    return AuthController.login()


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    return AuthController.logout()
