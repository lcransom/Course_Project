# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 12/03/2026
# File: forms.py
# Description: Define the WTForm for creating and editing muscle groups.

from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired


class MuscleGroupForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    target_region = StringField('Target Region', validators=[DataRequired()])
    description = TextAreaField('Description', validators=[DataRequired()])
    submit = SubmitField('Save')