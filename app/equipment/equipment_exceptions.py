# Authors: Levi Ransom, Roger Major
# Date: 12/03/2026
# File: equipment_exceptions.py
# Description: Define equipment data access and missing-record exceptions.

class EquipmentDataError(Exception):
    """Raised when equipment records cannot be loaded or saved."""


class EquipmentNotFoundError(Exception):
    """Raised when an equipment record cannot be found by id."""


class EquipmentInUseError(Exception):
    """Raised when equipment is still referenced by exercises."""
