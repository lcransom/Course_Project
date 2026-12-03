# Authors: Levi Ransom, Roger Major
# Date: 12/03/2026
# File: routes.py
# Description: Connect equipment list and CRUD URLs to controller actions.

from app.equipment import equipment_bp
from app.equipment.equipment_controller import EquipmentController


@equipment_bp.route("/equipment")
def list_equipment():
    return EquipmentController.list_equipment()


@equipment_bp.route("/equipment/create", methods=["GET", "POST"])
def create():
    return EquipmentController.create()


@equipment_bp.route("/equipment/<int:equipment_id>/edit", methods=["GET", "POST"])
def edit(equipment_id):
    return EquipmentController.edit(equipment_id)


@equipment_bp.route("/equipment/<int:equipment_id>/delete-confirm")
def delete_confirm(equipment_id):
    return EquipmentController.delete_confirm(equipment_id)


@equipment_bp.route("/equipment/<int:equipment_id>/delete", methods=["POST"])
def delete(equipment_id):
    return EquipmentController.delete(equipment_id)
