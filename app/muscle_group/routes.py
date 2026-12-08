# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 12/03/2026
# File: routes.py
# Description: Connect muscle group URLs to their controller actions.

from flask_login import login_required

from app.auth.auth_tools import role_required
from app.muscle_group import muscle_group_bp
from app.muscle_group.muscle_group_controller import MuscleGroupController


# List all muscle groups (with search)
@muscle_group_bp.route("/muscle-groups")
def list_muscle_groups():
    return MuscleGroupController.list_muscle_groups()


# Show form to create a new muscle group and handle submission
@muscle_group_bp.route("/muscle-groups/create", methods=["GET", "POST"])
@login_required
@role_required("admin")
def create():
    return MuscleGroupController.create()


# Show form to edit a muscle group and handle submission
@muscle_group_bp.route("/muscle-groups/<int:group_id>/edit", methods=["GET", "POST"])
@login_required
@role_required("admin")
def edit(group_id):
    return MuscleGroupController.edit(group_id)


# Show delete confirmation page
@muscle_group_bp.route("/muscle-groups/<int:group_id>/delete-confirm")
@login_required
@role_required("admin")
def delete_confirm(group_id):
    return MuscleGroupController.delete_confirm(group_id)


# Actually delete the record (POST only)
@muscle_group_bp.route("/muscle-groups/<int:group_id>/delete", methods=["POST"])
@login_required
@role_required("admin")
def delete(group_id):
    return MuscleGroupController.delete(group_id)