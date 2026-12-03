# Authors: Rithik Saini
# Date: 12/03/2026
# File: forms.py
# Description: Define validated fields for creating and editing workout sessions.

from flask_wtf import FlaskForm
from wtforms import DateField, IntegerField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, InputRequired, Length, NumberRange, Optional


class WorkoutSessionForm(FlaskForm):
    workout_date = DateField(
        "Workout Date", format="%Y-%m-%d", validators=[DataRequired()]
    )
    session_rating = IntegerField(
        "Session Rating (1-10)",
        validators=[InputRequired(), NumberRange(min=1, max=10)],
    )
    notes = TextAreaField("Notes", validators=[Optional()])
    photo_path = StringField(
        "Photo Path", validators=[Optional(), Length(max=255)]
    )
    submit = SubmitField("Save")
