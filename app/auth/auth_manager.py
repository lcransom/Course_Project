# Authors: Levi Ransom, Roger Major, Rithik Saini

from email_validator import EmailNotValidError, validate_email
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.auth.auth_exceptions import (
    AuthDataError,
    AuthError,
    AccountInputError,
    DuplicateAccountError,
    InvalidCredentialsError,
)
from app.auth.models import User
from app.workout_session.models import WorkoutSession
from extensions import db


class AuthManager:
    @staticmethod
    def register_user(username, email, password, role="user"):
        normalized_username = username.strip()
        if role not in {"user", "admin"}:
            raise AccountInputError("The selected account role is not valid.")
        if not normalized_username:
            raise AccountInputError("A username is required.")
        if len(normalized_username) < 3 or len(normalized_username) > 40:
            raise AccountInputError("Usernames must be between 3 and 40 characters.")
        try:
            normalized_email = validate_email(
                email.strip(), check_deliverability=False
            ).normalized.lower()
        except EmailNotValidError as error:
            raise AccountInputError("Enter a valid email address.") from error
        if len(password) < 10:
            raise AccountInputError("Passwords must contain at least 10 characters.")

        try:
            existing_user = db.session.scalar(
                db.select(User).where(
                    or_(
                        db.func.lower(User.username) == normalized_username.lower(),
                        db.func.lower(User.email) == normalized_email,
                    )
                )
            )
            if existing_user:
                raise DuplicateAccountError(
                    "That username or email is already registered."
                )

            first_account = db.session.scalar(db.select(db.func.count(User.user_id))) == 0
            user = User(
                username=normalized_username,
                email=normalized_email,
                role=role,
            )
            user.set_password(password)
            db.session.add(user)
            db.session.flush()
            if first_account:
                db.session.execute(
                    db.update(WorkoutSession)
                    .where(WorkoutSession.user_id.is_(None))
                    .values(user_id=user.user_id)
                )
            db.session.commit()
            return user
        except DuplicateAccountError:
            db.session.rollback()
            raise
        except IntegrityError as error:
            AuthManager.handle_exceptions(error)
        except SQLAlchemyError as error:
            AuthManager.handle_exceptions(error)

    @staticmethod
    def authenticate_user(username, password):
        try:
            user = db.session.scalar(
                db.select(User).where(
                    db.func.lower(User.username) == username.strip().lower()
                )
            )
            if user is None or not user.check_password(password):
                raise InvalidCredentialsError("Invalid username or password.")
            return user
        except InvalidCredentialsError:
            raise
        except SQLAlchemyError as error:
            AuthManager.handle_exceptions(error)

    @staticmethod
    def get_user_by_id(user_id):
        try:
            return db.session.get(User, user_id)
        except SQLAlchemyError as error:
            AuthManager.handle_exceptions(error)

    @staticmethod
    def handle_exceptions(error):
        db.session.rollback()
        if isinstance(error, IntegrityError):
            raise DuplicateAccountError(
                "That username or email is already registered."
            ) from error
        if isinstance(error, AuthError):
            raise error
        if isinstance(error, SQLAlchemyError):
            raise AuthDataError(
                "The account could not be saved. Please try again."
            ) from error
        raise error
