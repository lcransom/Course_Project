# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 12/03/2026
# File: routes.py
# Description: Connect workout session list and CRUD URLs to controller actions.

from app.workout_session import workout_session_bp
from app.workout_session.workout_controller import WorkoutController


@workout_session_bp.route("/workouts")
def list_workouts():
    return WorkoutController.list_workouts()


@workout_session_bp.route("/workouts/create", methods=["GET", "POST"])
def create():
    return WorkoutController.create()


@workout_session_bp.route("/workouts/<int:workout_id>/edit", methods=["GET", "POST"])
def edit(workout_id):
    return WorkoutController.edit(workout_id)


@workout_session_bp.route("/workouts/<int:workout_id>/delete-confirm")
def delete_confirm(workout_id):
    return WorkoutController.delete_confirm(workout_id)


@workout_session_bp.route("/workouts/<int:workout_id>/delete", methods=["POST"])
def delete(workout_id):
    return WorkoutController.delete(workout_id)
