# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 12/03/2026
# File: muscle_group_exceptions.py
# Description: Define muscle group exceptions for data access and missing records.


class MuscleGroupDataError(Exception):
    pass


class MuscleGroupNotFoundError(Exception):
    pass


class MuscleGroupInUseError(Exception):
    pass