# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 12/03/2026
# File: workout_exceptions.py
# Description: Define workout session data access and missing-record exceptions.

class WorkoutDataError(Exception):
    pass


class WorkoutNotFoundError(Exception):
    pass
