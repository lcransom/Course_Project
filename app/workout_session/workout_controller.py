# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 12/03/2026
# File: workout_controller.py
# Description: Handle workout session list and CRUD requests.

from flask import flash, redirect, render_template, request, url_for

from app.workout_session.forms import WorkoutSessionForm
from app.workout_session.workout_manager import WorkoutManager
from app.workout_session.workout_exceptions import WorkoutDataError


class WorkoutController:
    @staticmethod
    def list_workouts():
        workouts = WorkoutManager.get_all_workout_sessions()
        return render_template("workout_list.html", workouts=workouts)

    @staticmethod
    def create():
        form = WorkoutSessionForm()
        if form.validate_on_submit():
            try:
                WorkoutManager.create_workout_session(
                    WorkoutController._form_data(form)
                )
            except WorkoutDataError as error:
                flash(str(error), "error")
                return render_template(
                    "workout_form.html", form=form, action="create"
                )
            flash("Workout session created successfully.", "success")
            return redirect(url_for("workout_session.list_workouts"))
        WorkoutController._flash_form_errors(form)
        return render_template("workout_form.html", form=form, action="create")

    @staticmethod
    def edit(workout_id):
        workout = WorkoutManager.get_workout_session(workout_id)
        form = WorkoutSessionForm(obj=workout)
        if form.validate_on_submit():
            try:
                WorkoutManager.update_workout_session(
                    workout_id, WorkoutController._form_data(form)
                )
            except WorkoutDataError as error:
                flash(str(error), "error")
                return render_template(
                    "workout_form.html",
                    form=form,
                    action="edit",
                    workout=workout,
                )
            flash("Workout session updated successfully.", "success")
            return redirect(url_for("workout_session.list_workouts"))
        WorkoutController._flash_form_errors(form)
        return render_template(
            "workout_form.html", form=form, action="edit", workout=workout
        )

    @staticmethod
    def delete_confirm(workout_id):
        workout = WorkoutManager.get_workout_session(workout_id)
        return render_template("workout_confirm_delete.html", workout=workout)

    @staticmethod
    def delete(workout_id):
        try:
            WorkoutManager.delete_workout_session(workout_id)
        except WorkoutDataError as error:
            flash(str(error), "error")
            return redirect(url_for("workout_session.list_workouts"))
        flash("Workout session deleted successfully.", "info")
        return redirect(url_for("workout_session.list_workouts"))

    @staticmethod
    def _form_data(form):
        return {
            "workout_date": form.workout_date.data,
            "session_rating": form.session_rating.data,
            "notes": (form.notes.data or "").strip(),
            "photo_path": (form.photo_path.data or "").strip(),
        }

    @staticmethod
    def _flash_form_errors(form):
        if request.method == "POST":
            for field, errors in form.errors.items():
                for error in errors:
                    flash(f"{getattr(form, field).label.text}: {error}", "error")
