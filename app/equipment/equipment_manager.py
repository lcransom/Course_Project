# Authors: Levi Ransom, Roger Major
# Date: 12/03/2026
# File: equipment_manager.py
# Description: Retrieve and alter equipment records with SQLAlchemy ORM methods.

from typing import NoReturn

from flask import abort
from sqlalchemy.exc import SQLAlchemyError

from app.equipment.equipment_exceptions import (
    EquipmentDataError,
    EquipmentInUseError,
    EquipmentNotFoundError,
)
from app.core.models import Exercise
from app.equipment.models import Equipment
from extensions import db


class EquipmentManager:
    @staticmethod
    def handle_exceptions(error) -> NoReturn:
        """Roll back failed operations and translate expected data errors."""
        db.session.rollback()
        if isinstance(error, EquipmentNotFoundError):
            abort(404, description=str(error))
        if isinstance(error, SQLAlchemyError):
            raise EquipmentDataError(
                "The equipment operation could not be completed. Please try again."
            ) from error
        if isinstance(error, EquipmentDataError):
            abort(500, description=str(error))
        raise error

    @staticmethod
    def _get_or_raise(equipment_id):
        equipment = db.session.get(Equipment, equipment_id)
        if equipment is None:
            raise EquipmentNotFoundError(
                f"No equipment record was found with id {equipment_id}."
            )
        return equipment

    @staticmethod
    def get_all_equipment(category=None, sort_by="name", sort_order="asc", limit=None):
        try:
            statement = db.select(Equipment)
            sort_columns = {
                "name": Equipment.name,
                "category": Equipment.category,
                "target_muscle_focus": Equipment.target_muscle_focus,
            }
            if category:
                statement = statement.where(Equipment.category == category)

            sort_column = sort_columns.get(sort_by, Equipment.name)
            if sort_order == "desc":
                statement = statement.order_by(sort_column.desc())
            else:
                statement = statement.order_by(sort_column.asc())

            if limit is not None:
                statement = statement.limit(limit)

            return db.session.scalars(statement).all()
        except SQLAlchemyError as error:
            EquipmentManager.handle_exceptions(error)

    @staticmethod
    def get_equipment(equipment_id):
        #Return one equipment record or raise a not-found error.
        try:
            return EquipmentManager._get_or_raise(equipment_id)
        except EquipmentNotFoundError as error:
            EquipmentManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            EquipmentManager.handle_exceptions(error)

    @staticmethod
    def create_equipment(data):
        """Add and commit a new equipment record using the ORM."""
        try:
            equipment = Equipment(
                name=data["name"],
                category=data["category"],
                target_muscle_focus=data["target_muscle_focus"],
            )
            db.session.add(equipment)
            db.session.commit()
            return equipment.equipment_id
        except SQLAlchemyError as error:
            EquipmentManager.handle_exceptions(error)

    @staticmethod
    def update_equipment(equipment_id, data):
        #Update and commit an equipment record using the ORM.
        try:
            equipment = EquipmentManager._get_or_raise(equipment_id)
            equipment.name = data["name"]
            equipment.category = data["category"]
            equipment.target_muscle_focus = data["target_muscle_focus"]
            db.session.commit()
            return equipment
        except EquipmentNotFoundError as error:
            EquipmentManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            EquipmentManager.handle_exceptions(error)

    @staticmethod
    def delete_equipment(equipment_id):
        #Delete and commit an equipment record using the ORM.
        try:
            equipment = EquipmentManager._get_or_raise(equipment_id)
            # Keep equipment intact while exercises still reference it.
            in_use = db.session.scalar(
                db.select(
                    db.exists().where(Exercise.equipment_id == equipment_id)
                )
            )
            if in_use:
                raise EquipmentInUseError(
                    "This equipment is assigned to one or more exercises."
                )
            db.session.delete(equipment)
            db.session.commit()
        except EquipmentInUseError:
            db.session.rollback()
            raise
        except EquipmentNotFoundError as error:
            EquipmentManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            EquipmentManager.handle_exceptions(error)
