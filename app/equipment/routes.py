# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 12/03/2026
# File: routes.py
# Description: Connect equipment list and CRUD URLs to controller actions.

from flask_login import login_required

from app.auth.auth_tools import role_required
from app.equipment import equipment_bp
from app.equipment.equipment_controller import EquipmentController


@equipment_bp.route("/equipment")
def list_equipment():
    return EquipmentController.list_equipment()


@equipment_bp.route("/equipment/create", methods=["GET", "POST"])
@login_required
@role_required("admin")
def create():
    return EquipmentController.create()


@equipment_bp.route("/equipment/<int:equipment_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("admin")
def edit(equipment_id):
    return EquipmentController.edit(equipment_id)


@equipment_bp.route("/equipment/<int:equipment_id>/delete-confirm")
@login_required
@role_required("admin")
def delete_confirm(equipment_id):
    return EquipmentController.delete_confirm(equipment_id)


@equipment_bp.route("/equipment/<int:equipment_id>/delete", methods=["POST"])
@login_required
@role_required("admin")
def delete(equipment_id):
    return EquipmentController.delete(equipment_id)
