# Authors: Levi Ransom, Roger Major, Rithik Saini
# Date: 12/03/2026
# File: equipment_exceptions.py
# Description: Define equipment data access and missing-record exceptions.

class EquipmentDataError(Exception):
    pass


class EquipmentNotFoundError(Exception):
    pass


class EquipmentInUseError(Exception):
    pass
