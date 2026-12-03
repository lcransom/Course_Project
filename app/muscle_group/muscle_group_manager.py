# Authors:  Roger Major, levi Ransom
# Date: 12/03/2026
# File: muscle_group_manager.py
# Description: Retrieve, search, create, update, and delete muscle group records.

from typing import NoReturn

from flask import abort
from sqlalchemy import and_, or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import selectinload

from app.core.models import Exercise
from app.muscle_group.models import MuscleGroup
from app.muscle_group.muscle_group_exceptions import (
    MuscleGroupDataError,
    MuscleGroupInUseError,
    MuscleGroupNotFoundError,
)
from extensions import db


class MuscleGroupManager:

    @staticmethod
    def handle_exceptions(e) -> NoReturn:
        """Centralized exception handler for the Muscle Group domain."""
        db.session.rollback()
        if isinstance(e, MuscleGroupNotFoundError):
            abort(404, description=str(e))
        elif isinstance(e, MuscleGroupDataError):
            abort(500, description=str(e))
        elif isinstance(e, SQLAlchemyError):
            abort(500, description=f"A database error has occurred: {str(e)}")
        else:
            abort(500, description=str(e))



    @staticmethod
    def get_all_muscle_groups():
        try:
            statement = db.select(MuscleGroup).options(
                selectinload(MuscleGroup.exercises).joinedload(Exercise.equipment)
            )
            return db.session.scalars(statement).all()
        except Exception as e:
            MuscleGroupManager.handle_exceptions(e)

    @staticmethod
    def search_muscle_groups(search_query):
        if not search_query or not search_query.strip():
            return MuscleGroupManager.get_all_muscle_groups()
        terms = [term.strip() for term in search_query.split() if term.strip()]
        if not terms:
            return MuscleGroupManager.get_all_muscle_groups()
        try:
            statement = db.select(MuscleGroup).options(
                selectinload(MuscleGroup.exercises).joinedload(Exercise.equipment)
            )
            conditions = [
                or_(
                    MuscleGroup.name.like(f"%{term}%"),
                    MuscleGroup.target_region.like(f"%{term}%"),
                    MuscleGroup.description.like(f"%{term}%"),
                )
                for term in terms
            ]
            statement = statement.where(and_(*conditions))
            return db.session.scalars(statement).all()
        except Exception as e:
            MuscleGroupManager.handle_exceptions(e)

    @staticmethod
    def get_muscle_group(group_id):
        """Fetch a single muscle group by id. Raises NotFound if missing."""
        try:
            group = db.session.get(MuscleGroup, group_id)
            if not group:
                raise MuscleGroupNotFoundError(
                    f"No muscle group found with id {group_id}."
                )
            return group
        except MuscleGroupNotFoundError as e:
            MuscleGroupManager.handle_exceptions(e)
        except Exception as e:
            MuscleGroupManager.handle_exceptions(e)



    @staticmethod
    def create_muscle_group(data):
        """Create a new muscle group record using the ORM."""
        try:
            new_group = MuscleGroup(
                name=data["name"],
                target_region=data["target_region"],
                description=data["description"],
            )
            db.session.add(new_group)
            db.session.commit()
            return new_group.muscle_group_id
        except Exception as e:
            MuscleGroupManager.handle_exceptions(e)



    @staticmethod
    def update_muscle_group(group_id, data):
        """Update an existing muscle group record using the ORM."""
        try:
            group = db.session.get(MuscleGroup, group_id)
            if not group:
                raise MuscleGroupNotFoundError(
                    f"No muscle group found with id {group_id}."
                )
            group.name = data["name"]
            group.target_region = data["target_region"]
            group.description = data["description"]
            db.session.commit()
            return group
        except MuscleGroupNotFoundError as e:
            MuscleGroupManager.handle_exceptions(e)
        except Exception as e:
            MuscleGroupManager.handle_exceptions(e)



    @staticmethod
    def delete_muscle_group(group_id):
        """Delete a muscle group record using the ORM."""
        try:
            group = db.session.get(MuscleGroup, group_id)
            if not group:
                raise MuscleGroupNotFoundError(
                    f"No muscle group found with id {group_id}."
                )
            # Preserve exercises and their muscle-group relationship.
            if db.session.scalar(
                db.select(db.exists().where(Exercise.muscle_group_id == group_id))
            ):
                raise MuscleGroupInUseError(
                    "This muscle group is assigned to one or more exercises."
                )
            db.session.delete(group)
            db.session.commit()
            return True
        except MuscleGroupInUseError:
            db.session.rollback()
            raise
        except MuscleGroupNotFoundError as e:
            MuscleGroupManager.handle_exceptions(e)
        except Exception as e:
            MuscleGroupManager.handle_exceptions(e)