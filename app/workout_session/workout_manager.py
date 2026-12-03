# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 12/03/2026
# File: workout_manager.py
# Description: Retrieve and alter workout sessions with ORM methods.

from flask import abort
from sqlalchemy.exc import SQLAlchemyError

from app.core.models import WorkoutExercise
from app.workout_session.models import WorkoutSession
from app.workout_session.workout_exceptions import (
    WorkoutDataError,
    WorkoutNotFoundError,
)
from extensions import db


class WorkoutManager:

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

    @staticmethod
    def _get_or_raise(workout_id):
        workout = db.session.get(WorkoutSession, workout_id)
        if workout is None:
            raise WorkoutNotFoundError(
                f"No workout session was found with id {workout_id}."
            )
        return workout

    @staticmethod
    def get_all_workout_sessions():
        try:
            statement = db.select(WorkoutSession).order_by(
                WorkoutSession.workout_date.desc()
            )
            return db.session.scalars(statement).all()
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def get_workout_session(workout_id):
        try:
            return WorkoutManager._get_or_raise(workout_id)
        except WorkoutNotFoundError as error:
            WorkoutManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def create_workout_session(data):
        try:
            workout = WorkoutSession(
                workout_date=data["workout_date"],
                session_rating=data["session_rating"],
                notes=data.get("notes") or None,
                photo_path=data.get("photo_path") or None,
            )
            db.session.add(workout)
            db.session.commit()
            return workout.workout_id
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def update_workout_session(workout_id, data):
        try:
            workout = WorkoutManager._get_or_raise(workout_id)
            workout.workout_date = data["workout_date"]
            workout.session_rating = data["session_rating"]
            workout.notes = data.get("notes") or None
            workout.photo_path = data.get("photo_path") or None
            db.session.commit()
            return workout
        except WorkoutNotFoundError as error:
            WorkoutManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

    @staticmethod
    def delete_workout_session(workout_id):
        """Delete exercises and their session together in one transaction."""
        try:
            workout = WorkoutManager._get_or_raise(workout_id)
            # Explicit ORM deletes avoid orphaned workout_exercise rows even
            # when the SQLite foreign-key cascade is not enabled.
            related_exercises = db.session.scalars(
                db.select(WorkoutExercise).where(
                    WorkoutExercise.workout_id == workout_id
                )
            ).all()
            for related_exercise in related_exercises:
                db.session.delete(related_exercise)
            db.session.delete(workout)
            db.session.commit()
        except WorkoutNotFoundError as error:
            WorkoutManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            WorkoutManager.handle_exceptions(error)

