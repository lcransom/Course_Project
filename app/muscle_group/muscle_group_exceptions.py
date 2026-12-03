# Authors: Levi Ransom, Roger Major
# Date: 12/03/2026
# File: muscle_group_exceptions.py
# Description: Define muscle group exceptions for data access and missing records.


class MuscleGroupDataError(Exception):
    """Raised when muscle group records cannot be loaded or saved."""


class MuscleGroupNotFoundError(Exception):
    """Raised when a muscle group record cannot be found by id."""


class MuscleGroupInUseError(Exception):
    """Raised when a muscle group is still referenced by exercises."""