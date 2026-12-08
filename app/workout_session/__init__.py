# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 11/17/2026
# File: __init__.py
# Description: Define and configure the workout session Blueprint.

from flask import Blueprint

workout_session_bp = Blueprint(
    "workout_session",
    __name__,
    template_folder="templates",
    static_folder="static",
)
