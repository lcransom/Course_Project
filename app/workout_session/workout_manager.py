# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 12/03/2026
# File: workout_manager.py
# Description: Retrieve and alter workout sessions with ORM methods.

from flask import abort
from sqlalchemy.exc import SQLAlchemyError

from app.auth.auth_exceptions import AccessDeniedError
from app.core.models import Exercise, WorkoutExercise
from app.muscle_group.models import MuscleGroup
from app.workout_session.models import WorkoutCardioEntry, WorkoutSession
from app.workout_session.workout_exceptions import (
    WorkoutDataError,
    WorkoutNotFoundError,
)
from extensions import db


class WorkoutManager:
    workout_types = {"Push", "Pull", "Legs", "Cardio"}

    @staticmethod
    def _get_or_raise(workout_id, user_id=None, is_admin=False):
        workout = db.session.get(WorkoutSession, workout_id)
        if workout is None:
            raise WorkoutNotFoundError(
                f"No workout session was found with id {workout_id}."
            )
        if not is_admin and user_id is not None and workout.user_id != user_id:
            raise AccessDeniedError("You can only access your own workout sessions.")
        return workout

    @staticmethod
    def get_all_workout_sessions(user_id, is_admin=False):
        try:
            statement = db.select(WorkoutSession)
            if not is_admin:
                statement = statement.where(WorkoutSession.user_id == user_id)
            statement = statement.order_by(
                WorkoutSession.workout_date.desc()
            )
            return db.session.scalars(statement).all()
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def get_workout_session(workout_id, user_id, is_admin=False):
        try:
            return WorkoutManager._get_or_raise(workout_id, user_id, is_admin)
        except WorkoutNotFoundError as error:
            WorkoutManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def get_exercise_choices(workout_type):
        try:
            statement = db.select(Exercise).join(Exercise.muscle_group)
            target_groups = {
                "Push": ("Chest", "Shoulders", "Triceps"),
                "Pull": ("Back", "Biceps"),
                "Legs": ("Quadriceps", "Hamstrings", "Glutes", "Calves"),
            }
            if workout_type in target_groups:
                statement = statement.where(
                    MuscleGroup.name.in_(target_groups[workout_type])
                )
            return db.session.scalars(statement.order_by(Exercise.name.asc())).all()
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def create_workout_session(data, user_id):
        try:
            if data["workout_type"] not in WorkoutManager.workout_types:
                raise WorkoutDataError("Choose Push, Pull, Legs, or Cardio.")
            workout = WorkoutSession(
                user_id=user_id,
                workout_date=data["workout_date"],
                workout_type=data["workout_type"],
                session_rating=data["session_rating"],
                notes=data.get("notes") or None,
            )
            db.session.add(workout)
            db.session.commit()
            return workout.workout_id
        except WorkoutDataError:
            db.session.rollback()
            raise
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def update_workout_session(workout_id, user_id, is_admin, data):
        try:
            workout = WorkoutManager._get_or_raise(workout_id, user_id, is_admin)
            if (
                data["workout_type"] not in WorkoutManager.workout_types
                and data["workout_type"] != "other"
            ):
                raise WorkoutDataError("Choose a valid workout type.")
            if workout.workout_type != data["workout_type"] and (
                workout.workout_exercises or workout.cardio_entries
            ):
                raise WorkoutDataError(
                    "A workout type cannot be changed after entries have been added."
                )
            workout.workout_date = data["workout_date"]
            workout.workout_type = data["workout_type"]
            workout.session_rating = data["session_rating"]
            workout.notes = data.get("notes") or None
            db.session.commit()
            return workout
        except WorkoutDataError:
            db.session.rollback()
            raise
        except WorkoutNotFoundError as error:
            WorkoutManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def delete_workout_session(workout_id, user_id, is_admin=False):
        """Delete all entries and the workout together in one transaction."""
        try:
            workout = WorkoutManager._get_or_raise(workout_id, user_id, is_admin)
            related_exercises = db.session.scalars(
                db.select(WorkoutExercise).where(
                    WorkoutExercise.workout_id == workout_id
                )
            ).all()
            related_cardio = db.session.scalars(
                db.select(WorkoutCardioEntry).where(
                    WorkoutCardioEntry.workout_id == workout_id
                )
            ).all()
            for related_exercise in related_exercises:
                db.session.delete(related_exercise)
            for entry in related_cardio:
                db.session.delete(entry)
            db.session.delete(workout)
            db.session.commit()
        except WorkoutNotFoundError as error:
            WorkoutManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def add_strength_entry(workout_id, user_id, is_admin, data):
        try:
            workout = WorkoutManager._get_or_raise(workout_id, user_id, is_admin)
            if workout.workout_type == "Cardio":
                raise WorkoutDataError(
                    "Add an activity to a cardio workout instead."
                )
            exercise = db.session.get(Exercise, data["exercise_id"])
            if exercise is None:
                raise WorkoutNotFoundError("The selected exercise was not found.")
            if not WorkoutManager._exercise_matches_type(exercise, workout.workout_type):
                raise WorkoutDataError(
                    "Choose an exercise that matches this workout type."
                )
            entry = WorkoutExercise(
                workout_id=workout_id,
                exercise_id=exercise.exercise_id,
                sets_completed=data["sets_completed"],
                reps_completed=data["reps_completed"],
                weight_used=data["weight_used"],
            )
            db.session.add(entry)
            db.session.commit()
            return entry.workout_exercise_id
        except (WorkoutDataError, AccessDeniedError):
            db.session.rollback()
            raise
        except WorkoutNotFoundError as error:
            WorkoutManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def get_strength_entry(workout_id, entry_id, user_id, is_admin=False):
        try:
            WorkoutManager._get_or_raise(workout_id, user_id, is_admin)
            entry = db.session.get(WorkoutExercise, entry_id)
            if entry is None or entry.workout_id != workout_id:
                raise WorkoutNotFoundError("The workout exercise was not found.")
            return entry
        except WorkoutNotFoundError as error:
            WorkoutManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def update_strength_entry(workout_id, entry_id, user_id, is_admin, data):
        try:
            workout = WorkoutManager._get_or_raise(workout_id, user_id, is_admin)
            entry = db.session.get(WorkoutExercise, entry_id)
            if entry is None or entry.workout_id != workout_id:
                raise WorkoutNotFoundError("The workout exercise was not found.")
            exercise = db.session.get(Exercise, data["exercise_id"])
            if exercise is None:
                raise WorkoutNotFoundError("The selected exercise was not found.")
            if not WorkoutManager._exercise_matches_type(exercise, workout.workout_type):
                raise WorkoutDataError(
                    "Choose an exercise that matches this workout type."
                )
            entry.exercise_id = exercise.exercise_id
            entry.sets_completed = data["sets_completed"]
            entry.reps_completed = data["reps_completed"]
            entry.weight_used = data["weight_used"]
            db.session.commit()
            return entry
        except WorkoutDataError:
            db.session.rollback()
            raise
        except WorkoutNotFoundError as error:
            WorkoutManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def add_cardio_entry(workout_id, user_id, is_admin, data):
        try:
            workout = WorkoutManager._get_or_raise(workout_id, user_id, is_admin)
            if workout.workout_type != "Cardio":
                raise WorkoutDataError(
                    "Cardio activities can only be added to cardio workouts."
                )
            entry = WorkoutCardioEntry(
                workout_id=workout_id,
                activity_name=data["activity_name"].strip(),
                duration_minutes=data["duration_minutes"],
                distance_km=data.get("distance_km"),
                notes=(data.get("notes") or "").strip() or None,
            )
            db.session.add(entry)
            db.session.commit()
            return entry.cardio_entry_id
        except (WorkoutDataError, AccessDeniedError):
            db.session.rollback()
            raise
        except WorkoutNotFoundError as error:
            WorkoutManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def get_cardio_entry(workout_id, entry_id, user_id, is_admin=False):
        try:
            WorkoutManager._get_or_raise(workout_id, user_id, is_admin)
            entry = db.session.get(WorkoutCardioEntry, entry_id)
            if entry is None or entry.workout_id != workout_id:
                raise WorkoutNotFoundError("The cardio activity was not found.")
            return entry
        except WorkoutNotFoundError as error:
            WorkoutManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def update_cardio_entry(workout_id, entry_id, user_id, is_admin, data):
        try:
            workout = WorkoutManager._get_or_raise(workout_id, user_id, is_admin)
            if workout.workout_type != "Cardio":
                raise WorkoutDataError(
                    "Cardio activities can only be added to cardio workouts."
                )
            entry = db.session.get(WorkoutCardioEntry, entry_id)
            if entry is None or entry.workout_id != workout_id:
                raise WorkoutNotFoundError("The cardio activity was not found.")
            entry.activity_name = data["activity_name"].strip()
            entry.duration_minutes = data["duration_minutes"]
            entry.distance_km = data.get("distance_km")
            entry.notes = (data.get("notes") or "").strip() or None
            db.session.commit()
            return entry
        except WorkoutDataError:
            db.session.rollback()
            raise
        except WorkoutNotFoundError as error:
            WorkoutManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def delete_strength_entry(workout_id, entry_id, user_id, is_admin=False):
        try:
            WorkoutManager._get_or_raise(workout_id, user_id, is_admin)
            entry = db.session.get(WorkoutExercise, entry_id)
            if entry is None or entry.workout_id != workout_id:
                raise WorkoutNotFoundError("The workout exercise was not found.")
            db.session.delete(entry)
            db.session.commit()
        except WorkoutNotFoundError as error:
            WorkoutManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def delete_cardio_entry(workout_id, entry_id, user_id, is_admin=False):
        try:
            WorkoutManager._get_or_raise(workout_id, user_id, is_admin)
            entry = db.session.get(WorkoutCardioEntry, entry_id)
            if entry is None or entry.workout_id != workout_id:
                raise WorkoutNotFoundError("The cardio activity was not found.")
            db.session.delete(entry)
            db.session.commit()
        except WorkoutNotFoundError as error:
            WorkoutManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def set_progress_photo(workout_id, user_id, is_admin, filename):
        try:
            workout = WorkoutManager._get_or_raise(workout_id, user_id, is_admin)
            workout.photo_path = filename
            db.session.commit()
            return workout
        except WorkoutNotFoundError as error:
            WorkoutManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def _exercise_matches_type(exercise, workout_type):
        muscle_group = exercise.muscle_group.name
        groups_by_type = {
            "Push": {"Chest", "Shoulders", "Triceps"},
            "Pull": {"Back", "Biceps"},
            "Legs": {"Quadriceps", "Hamstrings", "Glutes", "Calves"},
        }
        return workout_type == "other" or muscle_group in groups_by_type.get(
            workout_type, set()
        )

    @staticmethod
    def handle_exceptions(error):
        """Roll back failed operations and expose expected errors safely."""
        db.session.rollback()
        if isinstance(error, WorkoutNotFoundError):
            abort(404, description=str(error))
        if isinstance(error, SQLAlchemyError):
            raise WorkoutDataError(
                "The workout session could not be saved. Please try again."
            ) from error
        if isinstance(error, WorkoutDataError):
            raise error
        raise error

