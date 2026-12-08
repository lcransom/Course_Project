# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 12/03/2026
# File: forms.py
# Description: Define validated fields for creating and editing equipment.

from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Length


class EquipmentForm(FlaskForm):
    name = StringField(
        "Name", validators=[DataRequired(), Length(max=80)]
    )
    category = StringField(
        "Category", validators=[DataRequired(), Length(max=80)]
    )
    target_muscle_focus = StringField(
        "Target Muscle Focus", validators=[DataRequired(), Length(max=120)]
    )
    submit = SubmitField("Save")
