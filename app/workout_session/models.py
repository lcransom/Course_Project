# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 11/17/2026
# File: models.py
# Description: Define the workout session database model and its exercises relationship.

from extensions import db


class WorkoutSession(db.Model):
    __tablename__ = "workout_session"

    workout_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=True)
    workout_date = db.Column(db.Date, nullable=False)
    workout_type = db.Column(db.String(20), nullable=False, default="other")
    session_rating = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text)
    photo_path = db.Column(db.String(255))

    user = db.relationship("User", back_populates="workout_sessions")
    workout_exercises = db.relationship(
        "WorkoutExercise", back_populates="workout_session"
    )
    cardio_entries = db.relationship(
        "WorkoutCardioEntry", back_populates="workout_session"
    )


class WorkoutCardioEntry(db.Model):
    __tablename__ = "workout_cardio_entry"

    cardio_entry_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    workout_id = db.Column(
        db.Integer, db.ForeignKey("workout_session.workout_id"), nullable=False
    )
    activity_name = db.Column(db.String(100), nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    distance_km = db.Column(db.Float)
    notes = db.Column(db.String(255))

    workout_session = db.relationship(
        "WorkoutSession", back_populates="cardio_entries"
    )
