class AuthError(Exception):
    """Base class for expected authentication and authorization errors."""


class InvalidCredentialsError(AuthError):
    """Raised when a login attempt has invalid credentials."""


class DuplicateAccountError(AuthError):
    """Raised when a username or email is already registered."""


class AccountInputError(AuthError):
    """Raised when account data does not meet the minimum requirements."""


class AccessDeniedError(AuthError):
    """Raised when a user attempts an action outside their permissions."""


class AuthDataError(AuthError):
    """Raised when an account operation fails because of a database error."""
