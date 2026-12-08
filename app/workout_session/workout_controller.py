# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 12/03/2026
# File: workout_controller.py
# Description: Handle workout session list and CRUD requests.

from flask import (
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)
from flask_login import current_user
from wtforms import SelectChoice

from app.auth.auth_exceptions import AccessDeniedError
from app.workout_session.forms import (
    CardioEntryForm,
    StrengthEntryForm,
    WorkoutSessionForm,
)
from app.workout_session.workout_manager import WorkoutManager
from app.workout_session.workout_exceptions import (
    WorkoutDataError,
    WorkoutNotFoundError,
)
from app.workout_session.photo_storage import (
    PhotoUploadError,
    ProgressPhotoStorage,
)


class WorkoutController:
    @staticmethod
    def list_workouts():
        workouts = WorkoutManager.get_all_workout_sessions(
            current_user.user_id, current_user.is_admin
        )
        return render_template("workout_list.html", workouts=workouts)

    @staticmethod
    def create():
        form = WorkoutSessionForm()
        if form.validate_on_submit():
            workout_id = WorkoutManager.create_workout_session(
                WorkoutController._form_data(form), current_user.user_id
            )
            flash("Workout started. Add your first exercise or activity.", "success")
            return redirect(url_for("workout_session.detail", workout_id=workout_id))
        WorkoutController._flash_errors(form)
        return render_template("workout_form.html", form=form, action="create")

    @staticmethod
    def edit(workout_id):
        workout = WorkoutManager.get_workout_session(
            workout_id, current_user.user_id, current_user.is_admin
        )
        form = WorkoutSessionForm(obj=workout)
        if workout.workout_type == "other":
            form.workout_type.choices = [
                *form.workout_type.choices,
                SelectChoice("other", "Uncategorized (existing session)"),
            ]
        if form.validate_on_submit():
            try:
                WorkoutManager.update_workout_session(
                    workout_id,
                    current_user.user_id,
                    current_user.is_admin,
                    WorkoutController._form_data(form),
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
            return redirect(url_for("workout_session.detail", workout_id=workout_id))
        WorkoutController._flash_errors(form)
        return render_template(
            "workout_form.html", form=form, action="edit", workout=workout
        )

    @staticmethod
    def detail(workout_id):
        workout = WorkoutManager.get_workout_session(
            workout_id, current_user.user_id, current_user.is_admin
        )
        strength_form = StrengthEntryForm()
        strength_form.exercise_id.choices = [
            SelectChoice(str(exercise.exercise_id), exercise.name)
            for exercise in WorkoutManager.get_exercise_choices(workout.workout_type)
        ]
        cardio_form = CardioEntryForm()
        return render_template(
            "workout_detail.html",
            workout=workout,
            strength_form=strength_form,
            cardio_form=cardio_form,
        )

    @staticmethod
    def add_strength_entry(workout_id):
        workout = WorkoutManager.get_workout_session(
            workout_id, current_user.user_id, current_user.is_admin
        )
        choices = WorkoutManager.get_exercise_choices(workout.workout_type)
        form = StrengthEntryForm()
        form.exercise_id.choices = [
            SelectChoice(str(exercise.exercise_id), exercise.name)
            for exercise in choices
        ]
        if not choices:
            flash("There are no exercises available for this workout type yet.", "error")
            return redirect(url_for("workout_session.detail", workout_id=workout_id))
        if form.validate_on_submit():
            try:
                WorkoutManager.add_strength_entry(
                    workout_id,
                    current_user.user_id,
                    current_user.is_admin,
                    {
                        "exercise_id": form.exercise_id.data,
                        "sets_completed": form.sets_completed.data,
                        "reps_completed": form.reps_completed.data,
                        "weight_used": form.weight_used.data,
                    },
                )
            except WorkoutDataError as error:
                flash(str(error), "error")
            else:
                flash("Exercise added to your workout.", "success")
                return redirect(
                    url_for("workout_session.detail", workout_id=workout_id)
                )
        else:
            WorkoutController._flash_errors(form)
        return redirect(url_for("workout_session.detail", workout_id=workout_id))

    @staticmethod
    def edit_strength_entry(workout_id, entry_id):
        entry = WorkoutManager.get_strength_entry(
            workout_id, entry_id, current_user.user_id, current_user.is_admin
        )
        workout = WorkoutManager.get_workout_session(
            workout_id, current_user.user_id, current_user.is_admin
        )
        form = StrengthEntryForm(obj=entry)
        choices = WorkoutManager.get_exercise_choices(workout.workout_type)
        if all(item.exercise_id != entry.exercise_id for item in choices):
            choices.append(entry.exercise)
        form.exercise_id.choices = [
            SelectChoice(str(exercise.exercise_id), exercise.name)
            for exercise in choices
        ]
        if form.validate_on_submit():
            try:
                WorkoutManager.update_strength_entry(
                    workout_id,
                    entry_id,
                    current_user.user_id,
                    current_user.is_admin,
                    {
                        "exercise_id": form.exercise_id.data,
                        "sets_completed": form.sets_completed.data,
                        "reps_completed": form.reps_completed.data,
                        "weight_used": form.weight_used.data,
                    },
                )
            except WorkoutDataError as error:
                flash(str(error), "error")
            else:
                flash("Exercise entry updated.", "success")
                return redirect(
                    url_for("workout_session.detail", workout_id=workout_id)
                )
        WorkoutController._flash_errors(form)
        return render_template(
            "workout_entry_form.html",
            form=form,
            workout=workout,
            entry_type="exercise",
            action="edit",
        )

    @staticmethod
    def add_cardio_entry(workout_id):
        WorkoutManager.get_workout_session(
            workout_id, current_user.user_id, current_user.is_admin
        )
        form = CardioEntryForm()
        if form.validate_on_submit():
            try:
                WorkoutManager.add_cardio_entry(
                    workout_id,
                    current_user.user_id,
                    current_user.is_admin,
                    {
                        "activity_name": form.activity_name.data,
                        "duration_minutes": form.duration_minutes.data,
                        "distance_km": form.distance_km.data,
                        "notes": form.notes.data,
                    },
                )
            except WorkoutDataError as error:
                flash(str(error), "error")
            else:
                flash("Cardio activity added to your workout.", "success")
                return redirect(
                    url_for("workout_session.detail", workout_id=workout_id)
                )
        else:
            WorkoutController._flash_errors(form)
        return redirect(url_for("workout_session.detail", workout_id=workout_id))

    @staticmethod
    def edit_cardio_entry(workout_id, entry_id):
        entry = WorkoutManager.get_cardio_entry(
            workout_id, entry_id, current_user.user_id, current_user.is_admin
        )
        workout = WorkoutManager.get_workout_session(
            workout_id, current_user.user_id, current_user.is_admin
        )
        form = CardioEntryForm(obj=entry)
        if form.validate_on_submit():
            try:
                WorkoutManager.update_cardio_entry(
                    workout_id,
                    entry_id,
                    current_user.user_id,
                    current_user.is_admin,
                    {
                        "activity_name": form.activity_name.data,
                        "duration_minutes": form.duration_minutes.data,
                        "distance_km": form.distance_km.data,
                        "notes": form.notes.data,
                    },
                )
            except WorkoutDataError as error:
                flash(str(error), "error")
            else:
                flash("Cardio activity updated.", "success")
                return redirect(
                    url_for("workout_session.detail", workout_id=workout_id)
                )
        WorkoutController._flash_errors(form)
        return render_template(
            "workout_entry_form.html",
            form=form,
            workout=workout,
            entry_type="cardio",
            action="edit",
        )

    @staticmethod
    def delete_strength_entry(workout_id, entry_id):
        WorkoutManager.delete_strength_entry(
            workout_id, entry_id, current_user.user_id, current_user.is_admin
        )
        flash("Exercise removed from your workout.", "info")
        return redirect(url_for("workout_session.detail", workout_id=workout_id))

    @staticmethod
    def delete_cardio_entry(workout_id, entry_id):
        WorkoutManager.delete_cardio_entry(
            workout_id, entry_id, current_user.user_id, current_user.is_admin
        )
        flash("Cardio activity removed from your workout.", "info")
        return redirect(url_for("workout_session.detail", workout_id=workout_id))

    @staticmethod
    def upload_photo(workout_id):
        workout = WorkoutManager.get_workout_session(
            workout_id, current_user.user_id, current_user.is_admin
        )
        folder = current_app.config["PROGRESS_PHOTO_FOLDER"]
        try:
            filename = ProgressPhotoStorage.save(request.files.get("photo"), folder)
        except PhotoUploadError as error:
            flash(str(error), "error")
            return redirect(url_for("workout_session.detail", workout_id=workout_id))

        old_filename = workout.photo_path
        try:
            WorkoutManager.set_progress_photo(
                workout_id,
                current_user.user_id,
                current_user.is_admin,
                filename,
            )
        except (WorkoutDataError, AccessDeniedError, WorkoutNotFoundError) as error:
            ProgressPhotoStorage.delete(filename, folder)
            if isinstance(error, WorkoutNotFoundError):
                abort(404, description=str(error))
            raise
        if old_filename:
            ProgressPhotoStorage.delete(old_filename, folder)
        flash("Progress photo saved.", "success")
        return redirect(url_for("workout_session.detail", workout_id=workout_id))

    @staticmethod
    def progress_photo(workout_id):
        workout = WorkoutManager.get_workout_session(
            workout_id, current_user.user_id, current_user.is_admin
        )
        if not workout.photo_path:
            abort(404)
        response = send_from_directory(
            current_app.config["PROGRESS_PHOTO_FOLDER"], workout.photo_path
        )
        response.headers["Cache-Control"] = "private, no-store"
        return response

    @staticmethod
    def delete_confirm(workout_id):
        workout = WorkoutManager.get_workout_session(
            workout_id, current_user.user_id, current_user.is_admin
        )
        return render_template("workout_confirm_delete.html", workout=workout)

    @staticmethod
    def delete(workout_id):
        workout = WorkoutManager.get_workout_session(
            workout_id, current_user.user_id, current_user.is_admin
        )
        photo_path = workout.photo_path
        WorkoutManager.delete_workout_session(
            workout_id, current_user.user_id, current_user.is_admin
        )
        if photo_path:
            ProgressPhotoStorage.delete(
                photo_path, current_app.config["PROGRESS_PHOTO_FOLDER"]
            )
        flash("Workout session deleted successfully.", "info")
        return redirect(url_for("workout_session.list_workouts"))

    @staticmethod
    def _form_data(form):
        return {
            "workout_date": form.workout_date.data,
            "workout_type": form.workout_type.data,
            "session_rating": form.session_rating.data,
            "notes": (form.notes.data or "").strip(),
        }

    @staticmethod
    def _flash_errors(form):
        if request.method == "POST":
            for field, errors in form.errors.items():
                for error in errors:
                    flash(f"{getattr(form, field).label.text}: {error}", "error")
