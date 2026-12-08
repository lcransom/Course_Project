# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 12/03/2026
# File: forms.py
# Description: Define validated fields for creating and editing workout sessions.

from datetime import date

from flask_wtf import FlaskForm
from wtforms import (
    DateField,
    FloatField,
    IntegerField,
    SelectChoice,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    InputRequired,
    Length,
    NumberRange,
    Optional,
)


class WorkoutSessionForm(FlaskForm):
    workout_date = DateField(
        "Workout Date", format="%Y-%m-%d", default=date.today, validators=[DataRequired()]
    )
    workout_type = SelectField(
        "Workout Type",
        choices=[
            SelectChoice("Push", "Push"),
            SelectChoice("Pull", "Pull"),
            SelectChoice("Legs", "Legs"),
            SelectChoice("Cardio", "Cardio"),
        ],
        validators=[DataRequired()],
    )
    session_rating = IntegerField(
        "Session Rating (1-10)",
        validators=[InputRequired(), NumberRange(min=1, max=10)],
    )
    notes = TextAreaField("Notes", validators=[Optional()])
    submit = SubmitField("Save workout")


class StrengthEntryForm(FlaskForm):
    exercise_id = SelectField(
        "Exercise", coerce=int, validators=[InputRequired()]
    )
    sets_completed = IntegerField(
        "Sets", validators=[InputRequired(), NumberRange(min=1, max=50)]
    )
    reps_completed = IntegerField(
        "Reps per set", validators=[InputRequired(), NumberRange(min=1, max=500)]
    )
    weight_used = FloatField(
        "Weight (kg)", validators=[InputRequired(), NumberRange(min=0, max=2000)]
    )
    submit = SubmitField("Add exercise")


class CardioEntryForm(FlaskForm):
    activity_name = StringField(
        "Activity", validators=[DataRequired(), Length(max=100)]
    )
    duration_minutes = IntegerField(
        "Duration (minutes)",
        validators=[InputRequired(), NumberRange(min=1, max=1440)],
    )
    distance_km = FloatField(
        "Distance (km)", validators=[Optional(), NumberRange(min=0, max=1000)]
    )
    notes = StringField("Notes", validators=[Optional(), Length(max=255)])
    submit = SubmitField("Add activity")
