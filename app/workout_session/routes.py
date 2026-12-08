# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 12/03/2026
# File: routes.py
# Description: Connect workout session list and CRUD URLs to controller actions.

from flask_login import login_required

from app.workout_session import workout_session_bp
from app.workout_session.workout_controller import WorkoutController


@workout_session_bp.route("/workouts")
@login_required
def list_workouts():
    return WorkoutController.list_workouts()


@workout_session_bp.route("/workouts/create", methods=["GET", "POST"])
@login_required
def create():
    return WorkoutController.create()


@workout_session_bp.route("/workouts/<int:workout_id>")
@login_required
def detail(workout_id):
    return WorkoutController.detail(workout_id)


@workout_session_bp.route("/workouts/<int:workout_id>/edit", methods=["GET", "POST"])
@login_required
def edit(workout_id):
    return WorkoutController.edit(workout_id)


@workout_session_bp.route("/workouts/<int:workout_id>/delete-confirm")
@login_required
def delete_confirm(workout_id):
    return WorkoutController.delete_confirm(workout_id)


@workout_session_bp.route("/workouts/<int:workout_id>/delete", methods=["POST"])
@login_required
def delete(workout_id):
    return WorkoutController.delete(workout_id)


@workout_session_bp.route(
    "/workouts/<int:workout_id>/exercises", methods=["POST"]
)
@login_required
def add_strength_entry(workout_id):
    return WorkoutController.add_strength_entry(workout_id)


@workout_session_bp.route(
    "/workouts/<int:workout_id>/exercises/<int:entry_id>/edit",
    methods=["GET", "POST"],
)
@login_required
def edit_strength_entry(workout_id, entry_id):
    return WorkoutController.edit_strength_entry(workout_id, entry_id)


@workout_session_bp.route(
    "/workouts/<int:workout_id>/exercises/<int:entry_id>/delete",
    methods=["POST"],
)
@login_required
def delete_strength_entry(workout_id, entry_id):
    return WorkoutController.delete_strength_entry(workout_id, entry_id)


@workout_session_bp.route(
    "/workouts/<int:workout_id>/cardio", methods=["POST"]
)
@login_required
def add_cardio_entry(workout_id):
    return WorkoutController.add_cardio_entry(workout_id)


@workout_session_bp.route(
    "/workouts/<int:workout_id>/cardio/<int:entry_id>/edit",
    methods=["GET", "POST"],
)
@login_required
def edit_cardio_entry(workout_id, entry_id):
    return WorkoutController.edit_cardio_entry(workout_id, entry_id)


@workout_session_bp.route(
    "/workouts/<int:workout_id>/cardio/<int:entry_id>/delete",
    methods=["POST"],
)
@login_required
def delete_cardio_entry(workout_id, entry_id):
    return WorkoutController.delete_cardio_entry(workout_id, entry_id)


@workout_session_bp.route(
    "/workouts/<int:workout_id>/photo", methods=["GET"]
)
@login_required
def progress_photo(workout_id):
    return WorkoutController.progress_photo(workout_id)


@workout_session_bp.route(
    "/workouts/<int:workout_id>/photo", methods=["POST"]
)
@login_required
def upload_photo(workout_id):
    return WorkoutController.upload_photo(workout_id)
