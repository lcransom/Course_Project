# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 11/17/2026
# File: __init__.py
# Description: Define and configure the equipment Blueprint.

from flask import Blueprint

equipment_bp = Blueprint(
    "equipment", __name__, template_folder="templates", static_folder="static"
)
